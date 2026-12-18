"""Create a fixed matched cohort and report paired measurements without pooling speakers."""
from __future__ import annotations

import argparse
import csv
from itertools import zip_longest
import json
from pathlib import Path
from statistics import mean

from experiments.summarize import cluster_interval, describe

KEYS = ("official_subset","speaker_id","sample","selection_seed","condition","attack_seed",
        "attack_parameters","crop_start_sample","expected_bits","trial")


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, keys=None):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def cohort(data, target):
    targets=[]
    for name in ("test-clean","test-other"):
        found={}
        src=data/"stage3"/name/"manifest.csv"
        for row in read(src):
            found.setdefault(row["speaker_id"],row)
        selected=[]
        for speaker in sorted(found,key=int)[:6]:
            row=found[speaker].copy()
            row["path"]=f"../../stage3/{name}/"+row["path"]
            selected.append(row)
        targets.append(selected)
    rows=[row for pair in zip_longest(*targets) for row in pair if row is not None]
    target.mkdir(parents=True,exist_ok=True)
    write(target/"manifest.csv",rows)
    for index in range(0,len(rows),2):
        write(target/f"shard{index//2+1:02}.csv",rows[index:index+2])


def metrics(group):
    row=describe(group,bootstrap=True)
    marked=group[0]["condition"]!="unmarked"
    permitted=[r for r in group if r["embedded"]=="1"]
    decoded=[r for r in group if r["decoded_bits"]]
    group_ci=cluster_interval(permitted,"complete_recovery") if permitted else (None,None)
    checks=[float(r["attack_ms"]) for r in group if r["attack_ms"]]
    wrong=sum(a!=b and b!="?" for r in decoded for a,b in zip(r["expected_bits"],r["decoded_bits"])) if marked else None
    denom=sum(len(r["expected_bits"]) for r in decoded) if marked else 0
    return {**row, "conditional_complete_recovery":row["complete_count"]/len(permitted) if marked and permitted else None,
            "conditional_ci95_low":group_ci[0],"conditional_ci95_high":group_ci[1],
            "formal_non_erasure_wrong_per_defined_output_bit":wrong/denom if denom else None,
            "distortion_ms":mean(checks) if checks else None}


def aggregate(baseline, shards, output):
    groups={}
    for name,paths in (("baseline",[baseline]),("wavmark",shards)):
        groups[name]=[r for p in paths for r in read(p)]
    join={tuple(row[k] for k in KEYS) for row in groups["baseline"]}
    other={tuple(row[k] for k in KEYS) for row in groups["wavmark"]}
    if join!=other or len(join)!=len(groups["baseline"]) or len(other)!=len(groups["wavmark"]):
        raise ValueError("Trial keys are not one-to-one.")
    combined=groups["baseline"]+groups["wavmark"]
    write(output/"matched_trials.csv",combined)
    result=[]
    for name,rows in groups.items():
        for designation in ("all","test-clean","test-other"):
            sub=[r for r in rows if designation=="all" or r["official_subset"]==designation]
            for condition in dict.fromkeys(row["condition"] for row in sub):
                result.append(dict(backend=name,subset=designation,condition=condition,
                                   **metrics([r for r in sub if r["condition"]==condition])))
            result.append(dict(backend=name,subset=designation,condition="all_marked",
                               **metrics([r for r in sub if r["condition"]!="unmarked"])))
    write(output/"matched_summary.csv",result)
    (output/"matched_pairing.json").write_text(json.dumps({"paired":len(join),"algorithms":list(groups),
                "speaker_counts":len({r["speaker_id"] for r in combined}),"key_fields":KEYS},indent=2)+"\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cohort",type=Path)
    p.add_argument("--data",type=Path)
    p.add_argument("--baseline",type=Path)
    p.add_argument("--wavmark",type=Path,nargs="+")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.cohort:
        cohort(a.data,a.cohort)
    else:
        aggregate(a.baseline,a.wavmark,a.out)

if __name__=="__main__":
    main()
