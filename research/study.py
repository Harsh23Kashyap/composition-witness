"""Exact additive-model fit and query-specific information audit."""
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dot(a, b):
    return sum((F(x)*F(y) for x, y in zip(a, b)), F(0))


def solve(a, b):
    """Return a canonical solution, null-space basis and coefficient rank."""
    n = len(a[0])
    m = [[F(x) for x in row] + [F(y)] for row, y in zip(a, b)]
    pivots = []
    for col in range(n):
        pivot = next((i for i in range(len(pivots), len(m)) if m[i][col]), None)
        if pivot is None:
            continue
        r = len(pivots)
        m[r], m[pivot] = m[pivot], m[r]
        divisor = m[r][col]
        m[r] = [v/divisor for v in m[r]]
        for i in range(len(m)):
            if i != r:
                factor = m[i][col]
                m[i] = [v-factor*w for v, w in zip(m[i], m[r])]
        pivots.append(col)
    if any(not any(row[:n]) and row[n] for row in m):
        return None, [], len(pivots)
    solution = [F(0)]*n
    for row, col in enumerate(pivots):
        solution[col] = m[row][n]
    basis = []
    for free in sorted(set(range(n))-set(pivots)):
        h = [F(0)]*n
        h[free] = F(1)
        for row, col in enumerate(pivots):
            h[col] = -m[row][free]
        basis.append(h)
    return solution, basis, len(pivots)


def validate_input(observations, q):
    if not observations or len(q) != 3 or not any(q):
        raise ValueError("Need observations and a nonzero three-module target")
    for vector in [q] + [x["counts"] for x in observations]:
        if len(vector) != 3 or any(type(x) is not int or x < 0 for x in vector) or not any(vector):
            raise ValueError("Counts must be three nonnegative integers with at least one module")
    for obs in observations:
        if any(type(obs[k]) is not int for k in ["t0", "t1"]):
            raise ValueError("Paired aggregate outcomes must be integers")


def audit(observations, q):
    validate_input(observations, q)
    a = [x["counts"] for x in observations]
    d = [x["t1"]-x["t0"] for x in observations]
    theta, basis, rank = solve(a, d)
    if theta is None:
        raise ValueError("Aggregate effects are inconsistent with the stable additive model")
    h = next((h for h in basis if dot(q, h)), None)
    presence = all(not q[j] or any(row[j] for row in a) for j in range(3))
    result = {"rank": rank, "determined": h is None,
              "presence_accept": presence, "full_rank_accept": rank == 3,
              "baseline_coefficients": list(map(str, theta)),
              "baseline_prediction": str(dot(q, theta)),
              "training_residual": [str(dot(row, theta)-y) for row, y in zip(a, d)]}
    if h is None:
        certificate, _, _ = solve([list(col) for col in zip(*a)], q)
        assert certificate is not None
        result.update(certificate=list(map(str, certificate)), determined_effect=str(dot(certificate, d)))
    else:
        minus = [v-w for v, w in zip(theta, h)]
        plus = [v+w for v, w in zip(theta, h)]
        result.update(null_direction=list(map(str, h)),
                      witness_minus=list(map(str, minus)), witness_plus=list(map(str, plus)),
                      target_minus=str(dot(q, minus)), target_plus=str(dot(q, plus)))
    return result


def verify_seal():
    seal = json.loads((ROOT/"inputs/seal.json").read_text())
    for path, digest in seal["files"].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest, path
    return seal


def run():
    seal = verify_seal()
    inputs = json.loads((ROOT/"inputs/cohort.json").read_text())
    records = []
    summary = Counter()
    for dataset in inputs["datasets"]:
        for q in inputs["queries"]:
            result = audit(dataset["observations"], q)
            truth = dot(q, dataset["authoring_truth_effects"])
            error = F(result["baseline_prediction"]) != truth
            result.update(id=len(records)+1, dataset_id=dataset["id"],
                          design_id=dataset["design_id"], family=dataset["family"],
                          world=dataset["world"], query=q, truth_effect=str(truth),
                          baseline_wrong=error)
            records.append(result)
            summary["contexts"] += 1
            summary["determined" if result["determined"] else "ambiguous"] += 1
            summary["baseline_wrong"] += error
            summary["ambiguous_baseline_matches_truth"] += not result["determined"] and not error
            for gate in ["presence", "full_rank"]:
                accept = result[gate+"_accept"]
                summary[gate+"_accept"] += accept
                summary[gate+"_false_assurance"] += accept and not result["determined"]
                summary[gate+"_unnecessary_rejection"] += not accept and result["determined"]
                summary[gate+"_accepted_wrong_prediction"] += accept and error
    return {"schema": "composition-witness-results-v1", "seal": seal,
            "scope": "Authored exact three-module linear additive specialization; no paper benchmark execution",
            "designs": len(inputs["designs"]), "datasets": len(inputs["datasets"]),
            "targets_per_dataset": len(inputs["queries"]), "summary": dict(summary), "records": records}


if __name__ == "__main__":
    result = run()
    out = ROOT/"results/study.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, indent=2))
