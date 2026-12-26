"""Coordinate-based chemical inventory; metal contacts are not covalent bonds.

This module certifies composition/connectivity only, not oxidation state,
stereochemistry, bond orders, solution speciation, or electronic multiplicity.
All atom indices in reports are zero based. Distances are in angstrom.
"""
from collections import Counter
from math import dist, isfinite

RADII = {"H": .31, "C": .76, "N": .71, "O": .66}
LIGAND = Counter(C=22, H=44, N=2, O=3)
NITRATE = Counter(N=1, O=3)


def read_xyz(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    n = int(lines[0])
    rows = [line.split() for line in lines[2:2+n]]
    if n < 1 or len(rows) != n or any(len(r) != 4 for r in rows):
        raise ValueError(f"malformed XYZ: {path}")
    atoms = [(r[0], tuple(map(float, r[1:]))) for r in rows]
    if any(not all(map(isfinite, p)) for _, p in atoms):
        raise ValueError("nonfinite coordinate")
    return atoms


def expected_composition(n_ligand, metal="La", n_nitrate=3, n_water=0):
    if any(type(x) is not int or x < 0 for x in (n_ligand, n_nitrate, n_water)):
        raise ValueError("counts must be nonnegative integers")
    c = Counter({metal: 1})
    for e, v in LIGAND.items():
        c[e] += n_ligand*v
    c.update(N=n_nitrate, O=3*n_nitrate+n_water, H=2*n_water)
    return +c


def inventory(atoms, bond_scale=1.20, contact_cutoff=3.0):
    metals = [i for i, (e, _) in enumerate(atoms) if e in ("La", "Lu")]
    if len(metals) != 1:
        raise ValueError("exactly one La/Lu required")
    metal = metals[0]
    ids = [i for i in range(len(atoms)) if i != metal]
    if any(atoms[i][0] not in RADII for i in ids):
        raise ValueError("unsupported element")
    graph = {i: set() for i in ids}
    for a, i in enumerate(ids):
        for j in ids[a+1:]:
            d = dist(atoms[i][1], atoms[j][1])
            if .4 < d <= bond_scale*(RADII[atoms[i][0]]+RADII[atoms[j][0]]):
                graph[i].add(j)
                graph[j].add(i)
    unseen, components = set(ids), []
    while unseen:
        todo, component = [min(unseen)], set()
        while todo:
            i = todo.pop()
            if i in component:
                continue
            component.add(i)
            todo.extend(graph[i]-component)
        unseen -= component
        components.append(sorted(component))
    counts = Counter()
    descriptions = []
    contacts = []
    for comp in components:
        formula = Counter(atoms[i][0] for i in comp)
        kind = ("ligand" if formula == LIGAND else "nitrate" if formula == NITRATE
                else "water" if formula == Counter(H=2, O=1) else "unresolved")
        counts[kind] += 1
        oxygens = [i for i in comp if atoms[i][0] == "O"]
        distances = {i: dist(atoms[i][1], atoms[metal][1]) for i in oxygens}
        bound = [i for i, d in distances.items() if d <= contact_cutoff]
        contacts.extend(bound)
        descriptions.append({"kind": kind, "atoms": comp, "composition": dict(formula),
                             "oxygen_distances_A": distances, "contact_oxygen_indices": bound})
    comp = Counter(e for e, _ in atoms)
    nL, nN, nW = counts["ligand"], counts["nitrate"], counts["water"]
    inner = sum(c["kind"] == "nitrate" and bool(c["contact_oxygen_indices"]) for c in descriptions)
    return {"n_atoms": len(atoms), "elements": dict(comp), "metal_id": atoms[metal][0],
            "n_ligand": nL, "n_nitrate_total": nN, "n_water": nW,
            "n_unresolved_components": counts["unresolved"],
            "formula_reconciled": comp == expected_composition(nL, atoms[metal][0], nN, nW),
            "n_nitrate_inner_geometric": inner, "n_nitrate_outer_geometric": nN-inner,
            "coordination_number_geometric": len(contacts), "contact_cutoff_A": contact_cutoff,
            "bond_scale": bond_scale, "components": descriptions,
            "formal_charge": None, "multiplicity": None,
            "charge_note": "XYZ does not determine charge or multiplicity"}
