"""Install the separated audiovisual skill bundle; preserve custom files with backups.

--skills-root installs all sibling skills at an existing agent's skills root.
Legacy --target paths ending in pi-ensayo-cinematografico install the same bundle
beside that entrypoint so its relative dependencies work. No profiles/auth changed.
"""
from __future__ import annotations
import argparse, hashlib, shutil, json
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
NAMES = ("produccion-audiovisual", "pi-ensayo-reflexivo-melancolico", "pi-ensayo-cinematografico",
         "gancho-texto-apilado", "subtitulos-inversos-palabra",
         "vhs-filtros-analogicos")
SOURCE = REPO / "skills/pi-ensayo-cinematografico"

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def sources(source):
    return [p for p in sorted(source.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and ".before-update-" not in p.name]

def preflight(target, update, source):
    target, source = target.resolve(), source.resolve()
    if target == source or source in target.parents or target in source.parents:
        raise ValueError("Installation target must be outside source skill")
    if target.is_symlink() or any(p.is_symlink() for p in sources(source)):
        raise ValueError("Reconcile symlinked skill before installing")
    conflicts = [str(p.relative_to(source)) for p in sources(source)
                 if (target / p.relative_to(source)).exists() and digest(p) != digest(target / p.relative_to(source))]
    if conflicts and not update:
        raise FileExistsError("Changed destination files preserved; compare before --update: " + ", ".join(conflicts))

def install(target: Path, update: bool, source: Path = SOURCE):
    target, source = target.resolve(), source.resolve()
    preflight(target, update, source)
    for p in sources(source):
        dest = target / p.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and digest(p) != digest(dest):
            backup = dest.with_name(dest.name + ".before-update-" + digest(dest)[:12])
            if not backup.exists(): shutil.copy2(dest, backup)
        shutil.copy2(p, dest)
    print(f"Installed {len(sources(source))} files: {target}")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target",type=Path,action="append",help="Legacy target ending in a known skill name")
    ap.add_argument("--skills-root",type=Path,action="append",help="Parent directory for the sibling skills")
    ap.add_argument("--update",action="store_true",help="Back up and replace only changed files of these skills")
    ap.add_argument("--dry-run",action="store_true")
    args=ap.parse_args()
    roots=list(args.skills_root or [])
    for t in args.target or []:
        if t.name not in NAMES: ap.error("--target must end in a bundle skill name; otherwise use --skills-root")
        roots.append(t.parent)
    if not roots: roots=[REPO / ".claude/skills", REPO / ".agents/skills"]
    roots=list(dict.fromkeys(p.resolve() for p in roots))
    jobs=[(root/name,REPO/"skills"/name) for root in roots for name in NAMES]
    # Reconcile ALL targets before writing any of them.
    for target,source in jobs: preflight(target,args.update,source)
    if args.dry_run:
        print(json.dumps({"targets":[str(t) for t,_ in jobs],"update":args.update},indent=2)); return
    for target,source in jobs: install(target,args.update,source)

if __name__=="__main__": main()
