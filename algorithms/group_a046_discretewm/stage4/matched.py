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
        "attack_parameters","crop_start_sample","expected_bits","trial","length_request_s","bits","crop_seed","payload_seed")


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
    denom=sum(len(r["decoded_bits"].replace("?", "")) for r in decoded) if marked else 0
    return {**row, "conditional_complete_recovery":row["complete_count"]/len(permitted) if marked and permitted else None,
            "conditional_ci95_low":group_ci[0],"conditional_ci95_high":group_ci[1],
            "formal_non_erasure_wrong_per_defined_output_bit":wrong/denom if denom else None,
            "distortion_ms":mean(checks) if checks else None}


def aggregate(baseline, shards, output, *, reference=None, lite_fixed=None, lite_localized=None,
              length=None, bits=None, conditions=(), exclude_conditions=(), allow_smoke=False):
    if reference:
        reference_rows = read(reference)
        groups = {name: [r for r in reference_rows if r["backend"] == name]
                  for name in ("baseline", "wavmark")}
    else:
        groups = {"baseline": read(baseline)}
        if shards:
            groups["wavmark"] = [r for p in shards for r in read(p)]
    for mode, path in (("fixed", lite_fixed), ("localized", lite_localized)):
        if path:
            model_rows = read(path)
            roles = {"formal", "smoke"} if allow_smoke else {"formal"}
            if any(r["backend"] != "discretewm_lite" or r.get("position_mode") != mode
                   or r.get("checkpoint_role") not in roles for r in model_rows):
                raise ValueError(f"Unexpected Member A backend, position mode or checkpoint role: {path}")
            if len({r["checkpoint_role"] for r in model_rows}) != 1:
                raise ValueError(f"Member A file must use exactly one checkpoint role: {path}")
            groups[f"discretewm_lite_{mode}"] = model_rows
    lite_roles = {r["checkpoint_role"] for method, rows in groups.items()
                  if method.startswith("discretewm_lite") for r in rows}
    if len(lite_roles) > 1:
        raise ValueError("Paired model modes must share the same checkpoint role.")

    pairs = None
    for name, rows in groups.items():
        selected = [r for r in rows if (length is None or r["length_request_s"] == length)
                    and (bits is None or int(r["bits"]) == bits)
                    and (not conditions or r["condition"] in conditions) and r["condition"] not in exclude_conditions]
        keys = {tuple(row[k] for k in KEYS) for row in selected}
        if not keys or len(keys) != len(selected) or (pairs is not None and keys != pairs):
            raise ValueError(f"Trial keys are empty or not one-to-one for {name}.")
        pairs = keys
        groups[name] = selected

    combined = [dict(row, method=name) for name, rows in groups.items() for row in rows]
    fields = list(dict.fromkeys(key for row in combined for key in row))
    output.mkdir(parents=True, exist_ok=True)
    write(output/"matched_trials.csv", combined, fields)
    result = []
    for name, rows in groups.items():
        for duration, width in sorted({(r["length_request_s"], r["bits"]) for r in rows}):
            size_rows = [r for r in rows if (r["length_request_s"], r["bits"]) == (duration, width)]
            for designation in ("all", "test-clean", "test-other"):
                sub = [r for r in size_rows if designation == "all" or r["official_subset"] == designation]
                split_conditions = {condition: [r for r in sub if r["condition"] == condition]
                                    for condition in dict.fromkeys(r["condition"] for r in sub)}
                split_conditions["all_marked"] = [r for r in sub if r["condition"] != "unmarked"]
                for condition, entries in split_conditions.items():
                    if entries:
                        result.append(dict(backend=entries[0]["backend"], method=name, subset=designation,
                                           position_mode=entries[0].get("position_mode"),
                                           checkpoint_role=entries[0].get("checkpoint_role"),
                                           length_request_s=duration, bits=width,
                                           condition=condition, **metrics(entries)))
    write(output/"matched_summary.csv",result)
    (output/"matched_pairing.json").write_text(json.dumps({"paired":len(pairs),"algorithms":list(groups),
                "checkpoint_role": next(iter(lite_roles), None),
                "speaker_counts":len({(r["official_subset"], r["speaker_id"]) for r in combined}),
                "length_request_s": length, "bits": bits, "conditions": list(conditions),
                "excluded_conditions": list(exclude_conditions),
                "key_fields":KEYS},indent=2)+"\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cohort",type=Path)
    p.add_argument("--data",type=Path)
    p.add_argument("--baseline",type=Path)
    p.add_argument("--wavmark",type=Path,nargs="+")
    p.add_argument("--reference-trials", type=Path)
    p.add_argument("--lite-fixed", type=Path)
    p.add_argument("--lite-localized", type=Path)
    p.add_argument("--length-request")
    p.add_argument("--payload-bits", type=int)
    p.add_argument("--condition", action="append", default=[])
    p.add_argument("--exclude-condition", action="append", default=[])
    p.add_argument("--allow-smoke", action="store_true")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.cohort:
        cohort(a.data,a.cohort)
    else:
        if not a.out or not (a.reference_trials or (a.baseline and (a.wavmark or a.lite_fixed or a.lite_localized))):
            p.error("Supply --out and either --reference-trials or --baseline with at least one comparison.")
        if a.reference_trials and (a.baseline or a.wavmark):
            p.error("--reference-trials already supplies Baseline and WavMark.")
        aggregate(a.baseline, a.wavmark, a.out, reference=a.reference_trials, lite_fixed=a.lite_fixed,
                  lite_localized=a.lite_localized, length=a.length_request, bits=a.payload_bits,
                  conditions=a.condition, exclude_conditions=a.exclude_condition, allow_smoke=a.allow_smoke)

if __name__=="__main__":
    main()
