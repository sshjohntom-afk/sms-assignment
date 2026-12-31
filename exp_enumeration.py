"""완전탐색 실험 (Claude 작성): CSV마다 find_best를 돌려 results/enumeration.csv에 저장한다."""
import argparse
import hashlib
import platform
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

from full_enumeration import find_best
from sms_core import load_jobs

RESULT_PATH = Path("results/enumeration.csv")


def load_done():
    if not RESULT_PATH.exists():
        return set()
    df = pd.read_csv(RESULT_PATH, dtype={"file_id": str})
    return set(zip(df["data"], df["file_id"], df["n"]))


def run_one(path, file_id, jobs):
    start = time.perf_counter()
    sequences, values, counts = find_best(jobs)
    seconds = time.perf_counter() - start
    return pd.DataFrame([
        {
            "data": path.name,
            "file_id": file_id,
            "n": len(jobs),
            "metric": metric,
            "best_value": float(values[metric]),
            "best_sequence": "-".join(str(j) for j in sequences[metric]),
            "best_count": counts[metric],
            "seconds": round(seconds, 3),
            "machine": f"{platform.system()} {platform.machine()}",
            "python": platform.python_version(),
            "run_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        for metric in values
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--n", nargs="+", type=int)
    args = parser.parse_args()

    RESULT_PATH.parent.mkdir(exist_ok=True)
    done = load_done()

    for path in args.paths:
        jobs = load_jobs(path)
        file_id = hashlib.md5(path.read_bytes()).hexdigest()[:8]
        for n in args.n or [len(jobs)]:
            if not 1 <= n <= len(jobs):
                print(f"\n[{path.name}] job이 {len(jobs)}개라 N={n}은 건너뜀")
                continue
            if (path.name, file_id, n) in done:
                print(f"\n[{path.name}, N={n}] 이미 끝난 실험이라 건너뜀")
                continue
            print(f"\n[{path.name}, N={n}] 실행 중...", flush=True)
            result = run_one(path, file_id, jobs[:n])
            result.to_csv(RESULT_PATH, mode="a", header=not RESULT_PATH.exists(), index=False)
            done.add((path.name, file_id, n))
            print(result[["metric", "best_value", "best_sequence", "best_count"]].to_string(index=False))
            print(f"걸린 시간: {result['seconds'].iloc[0]}초")


if __name__ == "__main__":
    main()
