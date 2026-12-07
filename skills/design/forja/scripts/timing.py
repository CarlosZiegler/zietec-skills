# -*- coding: utf-8 -*-
"""Forja · timing: records how long each stage of a run took, and how long it waited for the user (v4.1).

Why it exists: when someone asks "why does it take so long?", the answer has to come from the disk, not from memory.
Before v4.1 only three runs had any time written down. Each stage now opens a span; waiting for an answer (the single
question, the choice of a direction, a login) is its own kind of span, so the report separates work from waiting.

  python3 scripts/timing.py --ws . start <stage>     closes the open span and opens a work span (prepare, product, research,
                                                     directions, screens, documents, gates, delivery… any short name)
  python3 scripts/timing.py --ws . wait <what>       closes the open span and opens a waiting span ("directions", "codex login")
  python3 scripts/timing.py --ws . end               closes the open span (the last command of the run)
  python3 scripts/timing.py --ws . report [--md]     table per stage with work, waiting and total; --md prints it for the delivery message

Writes <ws>/state/timing.json: {"mode": "fast|full", "spans": [{"stage", "kind": "work|wait", "start", "end"}]}.
The mode comes from state/mode.json. Times are UTC, ISO 8601. `--at <ISO time>` sets the clock (tests and corrections).
The report exits with code 1 when there is nothing recorded: a report that measured nothing does not count.
"""
import argparse, datetime, json, os, sys


def now(at):
    if at:
        t = datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
    return datetime.datetime.now(datetime.timezone.utc)


def iso(t):
    return t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(x):
    return datetime.datetime.fromisoformat(x.replace("Z", "+00:00"))


def fmt(seconds):
    m = int(round(seconds / 60))
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def main():
    ap = argparse.ArgumentParser(description="Forja timing: how long each stage took")
    ap.add_argument("--ws", default=".")
    ap.add_argument("--at", default="", help="ISO time to use instead of now")
    ap.add_argument("--md", action="store_true", help="report as a Markdown table")
    ap.add_argument("action", choices=["start", "wait", "end", "report"])
    ap.add_argument("name", nargs="?", default="")
    a = ap.parse_args()
    path = os.path.join(a.ws, "state", "timing.json")
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        data = {"spans": []}
    spans = data.setdefault("spans", [])
    try:
        data["mode"] = json.load(open(os.path.join(a.ws, "state", "mode.json"), encoding="utf-8")).get("mode", "full")
    except (OSError, ValueError):
        data.setdefault("mode", "full")
    t = now(a.at)

    if a.action == "report":
        if not spans:
            print("timing: nothing recorded in state/timing.json (start the first stage with `timing.py start prepare`)")
            sys.exit(1)
        rows, order = {}, []
        for s in spans:
            end = parse(s["end"]) if s.get("end") else t
            sec = max(0.0, (end - parse(s["start"])).total_seconds())
            key = s["stage"] if s["kind"] == "work" else None
            if s["kind"] == "work":
                if key not in rows:
                    rows[key] = [0.0, 0.0]; order.append(key)
                rows[key][0] += sec
            else:   # waiting counts against the stage that was open before it (or its own name when it is the first span)
                prev = order[-1] if order else s["stage"]
                if prev not in rows:
                    rows[prev] = [0.0, 0.0]; order.append(prev)
                rows[prev][1] += sec
        work = sum(r[0] for r in rows.values()); wait = sum(r[1] for r in rows.values())
        is_open = any(not s.get("end") for s in spans)
        head = f"Forja timing · {data['mode']} mode · {len(order)} stages · work {fmt(work)} · waiting for the user {fmt(wait)} · total {fmt(work + wait)}" + (" · still running" if is_open else "")
        if a.md:
            print(head + "\n\n| Stage | Work | Waiting |\n|---|---|---|")
            for k in order:
                print(f"| {k} | {fmt(rows[k][0])} | {fmt(rows[k][1]) if rows[k][1] >= 30 else '—'} |")
        else:
            print(head)
            for k in order:
                print(f"  {k:<16} work {fmt(rows[k][0]):>12}   waiting {fmt(rows[k][1]) if rows[k][1] >= 30 else '—':>10}")
        return

    if a.action in ("start", "wait") and not a.name:
        sys.exit(f"timing: `{a.action}` needs a name (e.g. `timing.py {a.action} {'screens' if a.action == 'start' else 'directions'}`)")
    closed = None
    if spans and not spans[-1].get("end"):
        spans[-1]["end"] = iso(t); closed = spans[-1]
    if a.action in ("start", "wait"):
        spans.append({"stage": a.name, "kind": "work" if a.action == "start" else "wait", "start": iso(t)})
    elif not closed:
        print("timing: no open span to close")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if closed:
        sec = (parse(closed["end"]) - parse(closed["start"])).total_seconds()
        print(f"timing: {closed['stage']} ({closed['kind']}) closed after {fmt(sec)}" + (f" · {a.name} ({'work' if a.action == 'start' else 'waiting'}) started" if a.action != "end" else ""))
    elif a.action != "end":
        print(f"timing: {a.name} ({'work' if a.action == 'start' else 'waiting'}) started")


if __name__ == "__main__":
    main()
