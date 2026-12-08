"""Known answers, mutation detection, invariance and exact replay checks."""
import copy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from study import audit, run, dot
from check_study import check_record

ROOT = Path(__file__).resolve().parents[1]


def observations(rows, truth):
    return [{"counts": r, "t0":0, "t1":int(dot(r,truth))} for r in rows]


def main():
    known = [
        ([[1,0,0],[0,1,0],[0,0,1]], [1,2,1], [2,5,-1], True, "11"),
        ([[1,1,0],[0,0,1]], [1,0,0], [2,5,-1], False, "7"),
        ([[1,1,0],[0,0,1]], [1,1,0], [2,5,-1], True, "7"),
        ([[1,0,0],[0,1,0]], [0,0,1], [2,5,-1], False, "0"),
        ([[1,2,0],[0,0,1]], [1,2,1], [2,5,-1], True, "11"),
        ([[1,1,0],[2,1,0],[0,0,1]], [1,0,0], [2,5,-1], True, "2"),
        ([[1,1,0],[0,0,1]], [1,0,0], [0,0,0], False, "0"),
    ]
    for rows,q,truth,identified,value in known:
        answer = audit(observations(rows,truth),q)
        assert answer["determined"] == identified and answer["baseline_prediction"] == value
    result = json.loads((ROOT/"results/study.json").read_text())
    inputs = json.loads((ROOT/"inputs/cohort.json").read_text())
    datasets = {d["id"]:d for d in inputs["datasets"]}
    ambiguous = next(r for r in result["records"] if not r["determined"])
    identified = next(r for r in result["records"] if r["determined"])
    mutations = []
    for original,field,value in [
        (ambiguous,"determined", True), (ambiguous,"rank",3),
        (ambiguous,"null_direction",["1","0","0"]),
        (ambiguous,"witness_plus",["999","0","0"]),
        (identified,"certificate",["0"]*len(datasets[identified["dataset_id"]]["observations"])),
        (identified,"baseline_prediction","999"),
    ]:
        mutated=copy.deepcopy(original)
        mutated[field]=value
        try:
            check_record(mutated,datasets[original["dataset_id"]])
        except AssertionError:
            mutations.append(field)
        else:
            raise AssertionError("Undetected mutation: "+field)
    malformed = [
        ([],[1,0,0]), (observations([[1,1,0]],[2,5,-1]),[0,0,0]),
        ([{"counts":[-1,1,0],"t0":0,"t1":1}],[1,0,0]),
        ([{"counts":[1,True,0],"t0":0,"t1":1}],[1,0,0]),
        ([{"counts":[1,0,0],"t0":0,"t1":1}, {"counts":[1,0,0],"t0":0,"t1":2}],[1,0,0]),
    ]
    for obs,q in malformed:
        try:
            audit(obs,q)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed input accepted")
    invariance_counts = {k:0 for k in ["row_reversal","row_replication","column_permutation","outcome_units","shared_baseline"]}
    for record in result["records"]:
        dataset=datasets[record["dataset_id"]]
        obs=dataset["observations"]
        q=record["query"]
        reverse=list(reversed(obs))
        duplicate=obs+obs
        permuted=[dict(x,counts=[x["counts"][j] for j in [2,0,1]]) for x in obs]
        scaled=[dict(x,t0=x["t0"]*10,t1=x["t1"]*10) for x in obs]
        shifted=[dict(x,t0=x["t0"]+7*(i+1),t1=x["t1"]+7*(i+1)) for i,x in enumerate(obs)]
        for name, transformed, target in [
            ("row_reversal",reverse,q), ("row_replication",duplicate,q),
            ("column_permutation",permuted,[q[j] for j in [2,0,1]]),
            ("outcome_units",scaled,q), ("shared_baseline",shifted,q),
        ]:
            r=audit(transformed,target)
            for field in ["rank","determined","presence_accept","full_rank_accept"]:
                assert r[field] == record[field], (record["id"],name,field)
            truth=dataset["authoring_truth_effects"]
            if name=="column_permutation": truth=[truth[j] for j in [2,0,1]]
            if name=="outcome_units": truth=[x*10 for x in truth]
            check_record(dict(r,query=target,truth_effect=str(dot(target,truth)),
                              baseline_wrong=F(r["baseline_prediction"])!=dot(target,truth)),
                         dict(observations=transformed,authoring_truth_effects=truth))
            if record["determined"]:
                multiplier=10 if name=="outcome_units" else 1
                assert F(r["determined_effect"])==multiplier*F(record["determined_effect"])
            invariance_counts[name]+=1
    replay=(json.dumps(run(),indent=2)+"\n").encode()
    assert replay==(ROOT/"results/study.json").read_bytes()
    checks={"known_answers":len(known),"mutations_rejected":mutations,
            "malformed_rejected":len(malformed),"invariances":invariance_counts,
            "replay_byte_identical":True,"replay_sha256":hashlib.sha256(replay).hexdigest()}
    (ROOT/"results/controls.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(json.dumps(checks,indent=2))


if __name__=="__main__":
    main()
