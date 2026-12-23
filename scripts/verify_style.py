"""Validate the separated bundle, original café snapshot and optional installed copies/Dune master."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
NAMES=("produccion-audiovisual","pi-ensayo-reflexivo-melancolico","pi-ensayo-cinematografico","gancho-texto-apilado","subtitulos-inversos-palabra")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dossier",type=Path)
    ap.add_argument("--skills-root",type=Path,action="append",default=[])
    ap.add_argument("--json",type=Path)
    args=ap.parse_args()
    vp=REPO/"skills/produccion-audiovisual/scripts/validar_skill.py"
    spec=importlib.util.spec_from_file_location("bundle_validator",vp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    reports=[]; errors=[]
    for n in NAMES:
        source=REPO/"skills"/n
        r=m.validate(source);reports.append(r)
        errors.extend(f"{n}: {e}" for e in r["errors"])
        for root in args.skills_root:
            r=m.validate(root/n,source);reports.append(r)
            errors.extend(f"{root/n}: {e}" for e in r["errors"])
    snapshot=json.loads((REPO/"SNAPSHOT.json").read_text(encoding="utf-8-sig"))
    for item in snapshot["files"]:
        p=REPO/item["path"]
        if not p.is_file() or (m.digest(p)!=item["sha256"] and hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()!=item["sha256"]):errors.append("Original café changed: "+item["path"])
    dune=REPO/"skills/pi-ensayo-cinematografico"
    brief=json.loads((dune/"assets/brief.json").read_text(encoding="utf-8-sig"))
    if brief["authorization"]["paid_media"] or brief["authorization"]["publish"]:errors.append("Template implies publication or paid media")
    if args.dossier:
        reference=json.loads((dune/"references/DUNE-V4-APROBADO.json").read_text(encoding="utf-8-sig"))
        for item in reference["preserved_files"]:
            p=args.dossier/item["path"]
            if not p.is_file(): errors.append("Missing reference: "+item["path"])
            elif item.get("sha256") and m.digest(p)!=item["sha256"]: errors.append("Reference changed: "+item["path"])
    result={"ok":not errors,"errors":errors,"skills":len(NAMES),"reports":reports,"original_cafe_preserved":not any("café" in e for e in errors),"local_media_checked":bool(args.dossier),"model_evaluations_run":False}
    if args.json:
        args.json.parent.mkdir(parents=True,exist_ok=True);args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="reports"},ensure_ascii=False,indent=2))
    return 0 if result["ok"] else 1
if __name__=="__main__":raise SystemExit(main())
