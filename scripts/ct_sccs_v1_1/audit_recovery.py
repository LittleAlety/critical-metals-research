"""Reproducible, read-only legacy audit with append-only recovery outputs.

Run from repository root: python scripts/ct_sccs_v1_1/audit_recovery.py
No submission, cancellation, target fitting, or historical result rewriting.
"""
from pathlib import Path
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ct_sccs.identity import read_xyz, inventory
from ct_sccs.orca_audit import parse_orca,read_output
OUT = ROOT / "outputs/ct_sccs_v1_1"
PROGRAM = ROOT / "research_program/ct_sccs_v1_1"
NOW = datetime.now(timezone.utc).isoformat()


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


def table(name, rows):
    path = OUT/name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows({k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in r.items()} for r in rows)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return {"command": ["git", *args], "exit_code": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}


def audit_structures():
    rows, details = [], {}
    paths = sorted(set((ROOT/"structures/ct_sccs_v1").rglob("*.xyz")) |
                   set((ROOT/"calculations/ct_sccs_v1").rglob("*.xyz")) |
                   set((OUT/"raw_hpc").glob("*.xyz")))
    for p in paths:
        rel = p.relative_to(ROOT).as_posix()
        try:
            atoms = read_xyz(p)
            result = inventory(atoms)
            sensitivity = [inventory(atoms, bond_scale=s)["n_ligand"] for s in (1.10, 1.20, 1.25)]
            details[rel] = result
            row = {k:v for k,v in result.items() if k != "components"}
            row.update(path=rel, sha256=sha(p), ligand_count_bond_scale_sensitive=len(set(sensitivity)) != 1,
                       ligand_counts_110_120_125=sensitivity, audited_at_utc=NOW)
            rows.append(row)
        except (ValueError, KeyError) as exc:
            rows.append({"path": rel, "sha256": sha(p), "error": str(exc)})
    table("COMPLEX_STOICHIOMETRY_AUDIT.csv", rows)
    dump(OUT/"HISTORICAL_ML1_STRUCTURE_MAP.json", details)
    return rows


def audit_ligands():
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors, rdDetermineBonds
    data = json.loads((ROOT/"outputs/ct_sccs_v1/WP015/RESULTS.json").read_text())
    rows, donors = [], {}
    for old in data["ligands"]:
        m = Chem.MolFromSmiles(old["smiles"])
        formula = rdMolDescriptors.CalcMolFormula(m)
        key = Chem.MolToInchiKey(m)
        rows.append({"ligand_id": old["ligand_id"], "smiles": Chem.MolToSmiles(m), "inchi_key": key,
                     "formula": formula, "formula_matches": formula == old["formula"],
                     "key_matches": key == old["inchi_key"], "n_atoms_with_H": Chem.AddHs(m).GetNumAtoms(),
                     "scope": "repository identity only; paper figure correspondence requires independent checking"})
        donors[old["ligand_id"]] = [{"index": a.GetIdx(), "element": "O", "type": "carbonyl" if any(b.GetBondTypeAsDouble()==2 for b in a.GetBonds()) else "ether"} for a in m.GetAtoms() if a.GetSymbol()=="O"]
    table("LIGAND_IDENTITY_AUDIT.csv", rows)
    dump(OUT/"DONOR_ATOM_MAP.json", {"index_basis": "zero-based input SMILES, not canonical SMILES or XYZ", "ligands": donors})
    topology = []
    expected = {r["ligand_id"]: Chem.MolToSmiles(Chem.MolFromSmiles(r["smiles"])) for r in data["ligands"]}
    for p in sorted((ROOT/"structures/ct_sccs_v1/WP019").glob("*.xyz")):
        atoms = read_xyz(p)
        inv = inventory(atoms)
        ligid = p.stem.split("_")[1]
        result = {"path": p.relative_to(ROOT).as_posix(), "ligand_id": ligid}
        try:
            ids = next(c["atoms"] for c in inv["components"] if c["kind"] == "ligand")
            block = f"{len(ids)}\nligand fragment\n" + "\n".join(f"{atoms[i][0]} "+" ".join(map(str,atoms[i][1])) for i in ids)
            mol = Chem.MolFromXYZBlock(block)
            rdDetermineBonds.DetermineBonds(mol, charge=0, covFactor=1.2, useVdw=True)
            actual = Chem.MolToSmiles(Chem.RemoveHs(mol))
            result.update(canonical_smiles=actual, matches_repository_ligand=actual == expected[ligid])
        except (ValueError, RuntimeError) as exc:
            result.update(matches_repository_ligand=False, error=str(exc))
        topology.append(result)
    dump(OUT/"STRUCTURE_IDENTITY_TEST.json", {"checks": topology,
        "all_match_repository_ligand": all(r["matches_repository_ligand"] for r in topology),
        "scope": "coordinate-inferred bond topology of WP019; no paper-image or stereochemical certification"})


def audit_legacy():
    oldstate = json.loads((ROOT/"research_program/ct_sccs_v1/CURRENT_STATE.json").read_text())
    rows, placeholders, impacts, states = [], [], [], {}
    affected = {17,19,20,62,74,77,78,79,80} | set(range(24,37)) | set(range(38,45))
    graph = json.loads((ROOT/"research_program/ct_sccs_v1/DEPENDENCY_GRAPH.json").read_text())
    direct = {f"WP{i:03d}" for i in affected}
    transitive = set(direct)
    while True:
        extra = {n["id"] for n in graph["nodes"] if set(n.get("deps", [])) & transitive}
        if extra <= transitive:
            break
        transitive |= extra
    for i in range(1,81):
        wp = f"WP{i:03d}"
        d = ROOT/"outputs/ct_sccs_v1"/wp
        resultfile, reportfile = d/"RESULTS.json", d/"REPORT.md"
        try:
            result = json.loads(resultfile.read_text(encoding="utf-8")) if resultfile.exists() else {}
        except json.JSONDecodeError:
            result = {"parse_error": True}
        report = reportfile.read_text(encoding="utf-8") if reportfile.exists() else ""
        placeholder = bool(re.search(r"No detailed report supplied|TODO|PLACEHOLDER", report, re.I)) or len(report.strip()) < 100
        if placeholder:
            placeholders.append({"wp": wp, "path": reportfile.relative_to(ROOT).as_posix(), "report_chars": len(report), "reason": "missing/short/placeholder-marker; manual review required"})
        old = oldstate.get("engineering_states", {}).get(wp)
        rawstatus = result.get("status", result.get("scientific_status"))
        blocked = rawstatus in ("PROSPECTIVE_BLOCKED", "NOT_AVAILABLE", "BLOCKED", "PARTIAL_ACCEPTED") or result.get("benchmark_data_available") is False
        science = "IDENTITY_SCOPE_REOPENED" if wp in direct else "DEPENDENCY_REVIEW" if wp in transitive else "UNREVIEWED"
        if i in range(57,62):
            science = "PROSPECTIVE_BLOCKED"
        if i == 80:
            science = "PARTIAL_ACCEPTED_REOPENED"
        state = {"execution": old, "artifact_completeness": "INSUFFICIENT" if placeholder or not result else "PRESENT_NOT_CERTIFIED",
                 "scientific_evidence": science, "prediction_qualification": "NOT_QUALIFIED",
                 "dependency_satisfied_for_production": False, "scope": "ML1 control only" if wp in direct else "requires semantic audit"}
        states[wp] = state
        rows.append({"wp": wp, "legacy_execution": old, "result_status": rawstatus,
                     "results_present": resultfile.exists(), "report_present": reportfile.exists(),
                     "placeholder_flag": placeholder, "status_conflict": old == "EXECUTED_PASS" and blocked,
                     "scientific_evidence": science, "result_sha256": sha(resultfile) if resultfile.exists() else None,
                     "limitation": "file/content triage; does not certify historical execution or scientific validity"})
        if wp in transitive:
            impacts.append({"wp": wp, "impact": "direct scope review" if wp in direct else "transitive dependency review",
                            "invalid_scope": "ML3 joint ensemble / independent extraction prediction",
                            "retained_scope": "ML1 method/local-coordination control where applicable", "evidence": "WP019 raw coordinates and generator"})
    table("LEGACY_WP_AUDIT.csv", rows)
    table("PLACEHOLDER_REPORTS.csv", placeholders)
    table("CLAIM_IMPACT_MAP.csv", impacts)
    dump(OUT/"CURRENT_STATE_RECONCILED.json", {"generated_at_utc": NOW, "work_packages": states,
        "production_gate": "CLOSED: G19 independent method benchmark and G20 ML2/ML3 validation absent",
        "legacy_evidence_preserved": True, "audit_depth": "artifact and content triage, not full WP acceptance"})
    dump(OUT/"STATE_INCONSISTENCIES.json", [r for r in rows if r["status_conflict"]])
    return rows


def audit_raw():
    # Local external archive is cited by hash, never silently substituted for raw outputs.
    external = ROOT.parent/"_u405_hpc"
    paths = list(external.rglob("*.out")) + sorted(set((OUT/"raw_hpc").glob("*.out")) |
            {p.with_suffix("") for p in (OUT/"raw_hpc").glob("*.out.gz")})
    rows = []
    for p in sorted(paths):
        text = read_output(p)
        if "O   R   C   A" not in text and "FINAL SINGLE POINT ENERGY" not in text:
            continue
        r = parse_orca(text)
        import gzip
        rawbytes = p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+".gz").read_bytes())
        r.update(path=str(p), sha256=hashlib.sha256(rawbytes).hexdigest(), audited_at_utc=NOW)
        rows.append(r)
    table("ORCA_RAW_REPARSE.csv", rows)
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PROGRAM.mkdir(parents=True, exist_ok=True)
    baseline = {"checked_at_utc": NOW, "head": git("rev-parse", "HEAD"),
                "status": git("status", "--short"), "branches": git("branch", "-avv"),
                "remote_heads": git("ls-remote", "--heads", "origin"),
                "ancestor_reference_to_head": git("merge-base", "--is-ancestor", "8a08b5e", "HEAD"),
                "merge_base_u388": git("merge-base", "HEAD", "origin/research/u388-independent-parameters"),
                "merge_base_remote_same_named_old_branch": git("merge-base", "HEAD", "origin/research/u387-nonlinear-thermodynamic-response")}
    dump(PROGRAM/"BASELINE_SNAPSHOT.json", baseline)
    structures = audit_structures()
    audit_ligands()
    legacy = audit_legacy()
    raw = audit_raw()
    summary = {"generated_at_utc": NOW, "structure_count": len(structures),
               "ligand_count_distribution": dict(Counter(r.get("n_ligand", "error") for r in structures)),
               "formula_failures": [r["path"] for r in structures if not r.get("formula_reconciled")],
               "bond_scale_sensitive": [r["path"] for r in structures if r.get("ligand_count_bond_scale_sensitive")],
               "legacy_WP_count": len(legacy), "placeholder_reports": sum(r["placeholder_flag"] for r in legacy),
               "execution_scientific_conflicts": sum(r["status_conflict"] for r in legacy),
               "raw_output_count": len(raw),
               "r3": [r for r in raw if "raw_hpc" in r["path"] and "r3_" in r["path"]]}
    dump(OUT/"AUDIT_SUMMARY.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
