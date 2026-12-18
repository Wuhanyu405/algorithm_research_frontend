"""Readiness smoke test for the actual member-A package and an explicit checkpoint."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from experiments.backends import create_backend
from watermark.baseline import _read_wav


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wav",type=Path,required=True)
    parser.add_argument("--checkpoint",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--sha256", help="Independent expected checkpoint SHA256")
    parser.add_argument("--reviewed-source", action="store_true")
    parser.add_argument("--width", type=int, choices=(8,32), default=8)
    parser.add_argument("--position-mode", choices=("fixed","localized"), default="fixed")
    a=parser.parse_args()
    report={}
    try:
        if a.checkpoint is None or not a.checkpoint.is_file():
            raise FileNotFoundError("Member A checkpoint is unavailable; a real model is required.")
        if not a.reviewed_source or not a.sha256:
            raise ValueError("Supply independently verified SHA256 and reviewed model source.")
        with a.checkpoint.open("rb") as f:
            report["checkpoint_sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
        if report["checkpoint_sha256"] != a.sha256.lower():
            raise ValueError("Checkpoint SHA256 mismatch.")
        os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"]="1"
        api=create_backend("discretewm_lite",None,a.checkpoint,a.position_mode)
        with tempfile.TemporaryDirectory() as temporary:
            target=Path(temporary)/"roundtrip.wav"
            bits="10100101" if a.width==8 else "00000000101001011111000011000011"
            api.embed(a.wav,target,bits,42,len(_read_wav(a.wav)))
            prediction=api.extract(target,len(bits),42)["watermark"]
            report.update(expected=bits,actual=prediction,state="probe_passed" if prediction==bits else "mismatch")
    except (OSError,ValueError,ImportError,RuntimeError) as error:
        report.update(state="unavailable",detail=f"{type(error).__name__}: {error}")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(report["state"])
    return 0 if report["state"]=="probe_passed" else 2

if __name__=="__main__":
    raise SystemExit(main())
