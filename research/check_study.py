"""Independent determinant-based verification; does not import the evaluator."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def determinant(rows):
    if len(rows) == 1:
        return rows[0][0]
    return sum((-1)**j * value * determinant([r[:j]+r[j+1:] for r in rows[1:]])
               for j, value in enumerate(rows[0]))


def rank_by_minors(rows):
    for size in range(min(len(rows), len(rows[0])), 0, -1):
        for row_ids in combinations(range(len(rows)), size):
            for col_ids in combinations(range(len(rows[0])), size):
                if determinant([[rows[i][j] for j in col_ids] for i in row_ids]):
                    return size
    return 0


def inner(a, b):
    assert len(a) == len(b)
    return sum(Fraction(x)*Fraction(y) for x,y in zip(a,b))


def check_record(record, dataset):
    q = record["query"]
    rows = [obs["counts"] for obs in dataset["observations"]]
    effects = [obs["t1"]-obs["t0"] for obs in dataset["observations"]]
    rank = rank_by_minors(rows)
    identified = rank == rank_by_minors(rows+[q])
    assert record["rank"] == rank
    assert record["determined"] == identified
    assert record["presence_accept"] == all(q[j] == 0 or sum(row[j] for row in rows) > 0 for j in range(3))
    assert record["full_rank_accept"] == (rank == 3)
    assert len(record["baseline_coefficients"]) == 3
    residual = [inner(row, record["baseline_coefficients"])-d for row,d in zip(rows,effects)]
    assert all(r == 0 for r in residual)
    assert list(map(Fraction, record["training_residual"])) == residual
    predicted = inner(q, record["baseline_coefficients"])
    truth = inner(q, dataset["authoring_truth_effects"])
    assert Fraction(record["baseline_prediction"]) == predicted
    assert Fraction(record["truth_effect"]) == truth
    assert record["baseline_wrong"] == (predicted != truth)
    if identified:
        assert len(record["certificate"]) == len(rows)
        assert [inner(column, record["certificate"]) for column in zip(*rows)] == q
        assert Fraction(record["determined_effect"]) == inner(effects, record["certificate"]) == truth
    else:
        h = list(map(Fraction, record["null_direction"]))
        assert len(h) == 3 and inner(q, h) != 0
        assert all(inner(row, h) == 0 for row in rows)
        for sign, name in [(-1, "minus"), (1, "plus")]:
            witness = list(map(Fraction, record["witness_"+name]))
            assert witness == [Fraction(x)+sign*y for x,y in zip(record["baseline_coefficients"], h)]
            assert all(inner(row, witness) == d for row,d in zip(rows, effects))
            assert Fraction(record["target_"+name]) == inner(q, witness)
        assert record["target_minus"] != record["target_plus"]


def check(result, inputs):
    datasets = {d["id"]: d for d in inputs["datasets"]}
    assert (result["designs"], result["datasets"], result["targets_per_dataset"]) == (25,75,26)
    assert len(result["records"]) == 1950
    seen = set()
    counts = Counter()
    for index, record in enumerate(result["records"], 1):
        assert record["id"] == index
        dataset = datasets[record["dataset_id"]]
        assert record["query"] in inputs["queries"]
        key = (dataset["id"], tuple(record["query"]))
        assert key not in seen
        seen.add(key)
        for k in ["family", "design_id", "world"]:
            assert record[k] == dataset[k]
        check_record(record, dataset)
        determined = record["determined"]
        error = Fraction(record["baseline_prediction"]) != Fraction(record["truth_effect"])
        counts["contexts"] += 1
        counts["determined" if determined else "ambiguous"] += 1
        counts["baseline_wrong"] += error
        counts["ambiguous_baseline_matches_truth"] += not determined and not error
        for gate in ["presence", "full_rank"]:
            accept = record[gate+"_accept"]
            counts[gate+"_accept"] += accept
            counts[gate+"_false_assurance"] += accept and not determined
            counts[gate+"_unnecessary_rejection"] += not accept and determined
            counts[gate+"_accepted_wrong_prediction"] += accept and error
    assert dict(counts) == result["summary"]
    return {"contexts_checked": len(seen), "method": "exhaustive exact determinants of all relevant minors; certificate and witness multiplication", "summary": dict(counts)}


if __name__ == "__main__":
    raw = (ROOT/"results/study.json").read_bytes()
    inputs = json.loads((ROOT/"inputs/cohort.json").read_text())
    result = json.loads(raw)
    checks = check(result, inputs)
    checks["study_file_sha256"] = hashlib.sha256(raw).hexdigest()
    (ROOT/"results/independent-check.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(json.dumps(checks, indent=2))
