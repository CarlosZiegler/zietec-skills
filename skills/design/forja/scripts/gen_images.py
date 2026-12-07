#!/usr/bin/env python3
"""Generates the images of a Forja package with the user's Codex CLI (Codex's native image generation).

Usage:
    python3 gen_images.py build/images/prompts.json build/images [--only hero,onboarding] [--max-width 1600]

prompts.json:
{
  "style": "editorial photography, natural late-afternoon light, ...",   # common prefix (art direction)
  "avoid": "no text, no logos, no watermarks, ...",                      # common suffix
  "images": [
    {"id": "hero", "prompt": "a 38-year-old woman ...", "format": "4:5", "alt": {"pt": "...", "en": "...", "de": "..."}}
  ]
}

For each image:
  1. runs `codex exec` asking for the generation with the image tool and the file saved as <id>.png;
  2. if Codex does not save it in the requested place, takes the newest image in ~/.codex/generated_images;
  3. converts it to WebP (configurable maximum width) and writes <id>.webp;
  4. records prompt, format and alt in manifest.json (to regenerate or swap later).

Requirements: `codex` on the PATH and logged in (`codex login` or `codex login --device-auth`), Python 3.11+ and Pillow.
Never generate identifiable real people, logos or third-party brands.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

FORMATS = {"1:1": "1024x1024", "4:5": "1024x1280", "3:4": "1024x1365", "9:16": "1024x1792", "16:9": "1792x1024", "3:2": "1536x1024", "2:3": "1024x1536"}


def newest_generated(since: float) -> pathlib.Path | None:
    base = pathlib.Path(os.environ.get("CODEX_HOME", pathlib.Path.home() / ".codex")) / "generated_images"
    if not base.exists():
        return None
    files = [p for p in base.rglob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and p.stat().st_mtime >= since]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def generate(item: dict, style: str, avoid: str, outdir: pathlib.Path, timeout: int) -> pathlib.Path:
    target = outdir / f"{item['id']}.png"
    size = FORMATS.get(item.get("format", "1:1"), "1024x1024")
    # `ref`: list of reference images (the same person or the same base body across several images)
    refs = [pathlib.Path(x) if os.path.isabs(x) else outdir / x for x in item.get("ref", [])]
    refs = [x for x in refs if x.exists()]
    ref_txt = "Keep the same subject, style and framing as the attached reference image(s). " if refs else ""
    prompt = (
        "Use your image generation tool to create exactly one image. Do not write code, do not use any other tool.\n"
        f"Size/aspect: {size} ({item.get('format', '1:1')}).\n"
        f"Image description: {ref_txt}{style} {item['prompt']} {avoid}\n"
        "Do not try to save, move or rename the file. When the image is generated, reply only with the word done."
    )
    # v2.16.2: asking "Save the final image as <id>.png" made Codex call another tool to copy the file and
    # wait for approval until the timeout (real case: 420 s per image). The image stays in
    # ~/.codex/generated_images and is collected below.
    start = time.time() - 1
    cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(outdir)]
    for ref in refs:
        cmd += ["-i", str(ref)]
    cmd += ["--", prompt] if refs else [prompt]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)   # without a terminal Codex waited for input until the timeout
    if r.returncode != 0:
        raise RuntimeError(f"codex exec failed for {item['id']}: {r.stderr[-800:]}")
    if target.exists() and target.stat().st_mtime >= start:
        return target
    found = newest_generated(start)
    if found is None:
        raise RuntimeError(f"no image found for {item['id']}; codex output: {r.stdout[-800:]}")
    target.write_bytes(found.read_bytes())
    return target


def to_webp(png: pathlib.Path, max_width: int) -> pathlib.Path:
    from PIL import Image

    img = Image.open(png).convert("RGB")
    if img.width > max_width:
        img = img.resize((max_width, round(img.height * max_width / img.width)), Image.LANCZOS)
    out = png.with_suffix(".webp")
    img.save(out, "WEBP", quality=82, method=6)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompts")
    ap.add_argument("outdir")
    ap.add_argument("--only", default="")
    ap.add_argument("--max-width", type=int, default=1600)
    ap.add_argument("--timeout", type=int, default=420)
    a = ap.parse_args()

    spec = json.loads(pathlib.Path(a.prompts).read_text())
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    only = {x for x in a.only.split(",") if x}
    manifest_path = outdir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}

    errors = 0
    for item in spec["images"]:
        if only and item["id"] not in only:
            continue
        try:
            png = generate(item, spec.get("style", ""), spec.get("avoid", ""), outdir, a.timeout)
            webp = to_webp(png, a.max_width)
            manifest[item["id"]] = {"file": webp.name, "prompt": item["prompt"], "format": item.get("format", "1:1"), "alt": item.get("alt", {}), "generated_at": time.strftime("%Y-%m-%d %H:%M")}
            print(f"ok  {item['id']} -> {webp}")
        except Exception as e:  # carry on with the others; the package uses the placeholder for this one
            errors += 1
            print(f"ERROR {item['id']}: {e}", file=sys.stderr)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
