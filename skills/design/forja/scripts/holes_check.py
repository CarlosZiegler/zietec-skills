# -*- coding: utf-8 -*-
# Forja · holes_check: finds a hole {{ a.b }} in a text position whose value, in the logic block, is HTML (e.g. an <svg>).
# The runtime escapes every hole, so that HTML shows up as code on the screen. Icon per item: render the N icons
# in the template and show only the one of the category by class (class="mi ic-{{ x.c }}" + CSS), or use sc-if per category.
# Usage: python3 scripts/holes_check.py project/*.dc.html   (exits with code 1 if there is a FAIL)
import re,sys
def check(src):
    out=[]
    body=src.split('data-dc-script')[0]
    # strip attributes so only text holes are left
    noattr=re.sub(r'="[^"]*"','=""',body)
    keys=set(m.group(1) for m in re.finditer(r'>[^<]*\{\{\s*[\w$]+\.(\w+)\s*\}\}',noattr))
    keys|=set(m.group(1) for m in re.finditer(r'>[^<]*\{\{\s*(\w+)\s*\}\}',noattr))
    logic=src[src.find('data-dc-script'):] if 'data-dc-script' in src else ''
    for k in keys:
        if re.search(r'"%s":\s*"\s*<'%re.escape(k),logic) or re.search(r"\b%s\s*:\s*'<"%re.escape(k),logic):
            out.append(k)
    return out
if __name__=="__main__":
    bad=0
    for f in sys.argv[1:]:
        r=check(open(f).read())
        if r:
            t=re.search(r'<title>([^<]*)',open(f).read()); bad+=1
            print("FAIL",f.split('/')[-1],t.group(1) if t else '',r)
    print("files:",len(sys.argv)-1,"fail:",bad)
    sys.exit(1 if bad else 0)
