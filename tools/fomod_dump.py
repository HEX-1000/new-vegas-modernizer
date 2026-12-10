"""Print a FOMOD ModuleConfig.xml as a readable outline: required files, steps, groups, options, files, conditions."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def strip(tag):
    return tag.split("}")[-1]


def files_of(el, indent):
    out = []
    for f in el:
        t = strip(f.tag)
        if t in ("file", "folder"):
            out.append(f"{indent}{t}: {f.get('source')!r} -> {f.get('destination')!r} prio={f.get('priority')}")
    return out


def conds(el):
    parts = []
    for c in el.iter():
        t = strip(c.tag)
        if t == "flagDependency":
            parts.append(f"flag {c.get('flag')}={c.get('value')}")
        elif t == "fileDependency":
            parts.append(f"file {c.get('file')} {c.get('state')}")
    return parts


def main(path):
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            root = ET.fromstring(raw.decode(enc))
            break
        except Exception:
            continue
    print("module:", root.findtext("{*}moduleName") or root.findtext("moduleName"))
    for child in root:
        t = strip(child.tag)
        if t == "requiredInstallFiles":
            print("REQUIRED:")
            print("\n".join(files_of(child, "  ")))
        elif t == "installSteps":
            for step in child:
                vis = step.find("{*}visible") if step.find("{*}visible") is not None else step.find("visible")
                print(f"STEP {step.get('name')!r}" + (f" visible-if {conds(vis)}" if vis is not None else ""))
                for group in step.iter():
                    if strip(group.tag) != "group":
                        continue
                    print(f"  GROUP {group.get('name')!r} type={group.get('type')}")
                    for plugin in group.iter():
                        if strip(plugin.tag) != "plugin":
                            continue
                        tdesc = None
                        for x in plugin.iter():
                            if strip(x.tag) == "type":
                                tdesc = x.get("name")
                        print(f"    OPTION {plugin.get('name')!r} default-type={tdesc}")
                        for x in plugin:
                            if strip(x.tag) == "files":
                                print("\n".join(files_of(x, "      ")))
                            if strip(x.tag) == "conditionFlags":
                                print("      sets flags:", [(f.get("name"), f.text) for f in x])
                            if strip(x.tag) == "typeDescriptor":
                                for pat in x.iter():
                                    if strip(pat.tag) == "pattern":
                                        print("      type pattern:", conds(pat), [y.get("name") for y in pat.iter() if strip(y.tag) == "type"])
        elif t == "conditionalFileInstalls":
            print("CONDITIONAL:")
            for pat in child.iter():
                if strip(pat.tag) == "pattern":
                    print("  if", conds(pat))
                    for x in pat:
                        if strip(x.tag) == "files":
                            print("\n".join(files_of(x, "    ")))


if __name__ == "__main__":
    main(sys.argv[1])
