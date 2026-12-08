"""Author the finite composition cohort without evaluating any policy."""
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {
    "bundled-pair": [[1, 1, 0], [0, 0, 1]],
    "all-together": [[1, 1, 1]],
    "paired-cycle": [[1, 1, 0], [0, 1, 1], [1, 0, 1]],
    "singleton-basis": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    "proportional": [[1, 1, 1], [2, 2, 2]],
    "missing-module": [[1, 0, 0], [0, 1, 0]],
    "linked-ratio": [[1, 2, 0], [0, 0, 1]],
    "coupled-chain": [[1, 1, 0], [0, 1, 1]],
    "repeat-separates": [[1, 1, 0], [2, 1, 0], [0, 0, 1]],
}
WORLDS = [[2, 5, -1], [-3, 1, 4], [0, 0, 0]]


def generate():
    designs = []
    for family, base in FAMILIES.items():
        seen = set()
        for perm in itertools.permutations(range(3)):
            rows = tuple(sorted(tuple(row[j] for j in perm) for row in base))
            if rows in seen:
                continue
            seen.add(rows)
            designs.append({"id": len(designs) + 1, "family": family,
                            "counts": [list(row) for row in rows], "permutation": list(perm)})
    datasets = []
    for design in designs:
        for world, truth in enumerate(WORLDS, 1):
            observations = []
            for row in design["counts"]:
                observations.append({"counts": row, "t0": 0,
                                     "t1": sum(a*b for a, b in zip(row, truth))})
            datasets.append({"id": len(datasets)+1, "design_id": design["id"],
                             "family": design["family"], "world": world,
                             "observations": observations,
                             "authoring_truth_effects": truth})
    return {"schema": "composition-witness-inputs-v1", "modules": ["A", "B", "C"],
            "designs": designs, "datasets": datasets,
            "queries": [list(q) for q in itertools.product(range(3), repeat=3) if any(q)]}


if __name__ == "__main__":
    out = ROOT / "inputs/cohort.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(generate(), indent=2) + "\n")
    print(out)
