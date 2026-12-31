"""GA 반복 실험 (Claude 작성): seed를 바꿔 run_ga를 돌리고 완전탐색 최적값과의 gap을 저장한다."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import pandas as pd

from ga_core import PARAMS, run_ga
from sms_core import load_jobs

ENUM_PATH = Path("results/enumeration.csv")
RUN_PATH = Path("results/ga_runs.csv")
LOG_PATH = Path("results/ga_logs.csv")
METRICS = ["Total Flowtime", "Makespan", "Total Tardiness", "Total Weighted Tardiness"]
CONDITIONS = {
    "baseline": dict(PARAMS),
    "swap": dict(PARAMS, MUT_METHOD="swap"),
    "insertion": dict(PARAMS, MUT_METHOD="insertion"),
    "insertion_seq": dict(PARAMS, MUT_METHOD="insertion", DUP_KEY="sequence"),
    "inversion_seq": dict(PARAMS, DUP_KEY="sequence"),
    "seq_mut03": dict(PARAMS, MUT_METHOD="insertion", DUP_KEY="sequence", MUT_RATE=0.3),
    "seq_mut06": dict(PARAMS, MUT_METHOD="insertion", DUP_KEY="sequence", MUT_RATE=0.6),
    "seq_mut10": dict(PARAMS, MUT_METHOD="insertion", DUP_KEY="sequence", MUT_RATE=1.0),
}


def load_optimal(file_id, n):
    df = pd.read_csv(ENUM_PATH, dtype={"file_id": str})
    df = df[(df["file_id"] == file_id) & (df["n"] == n)]
    if df.empty:
        raise SystemExit("완전탐색 결과가 없음: exp_enumeration.py를 먼저 실행")
    return dict(zip(df["metric"], df["best_value"]))


def load_runs():
    if not RUN_PATH.exists():
        return pd.DataFrame(columns=["file_id", "condition", "metric", "seed", "params"])
    return pd.read_csv(RUN_PATH, dtype={"file_id": str})


def append(rows, path):
    pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)


def run_one(jobs, metric, params, seed, optimal):
    start = time.perf_counter()
    sequence, cost, log = run_ga(jobs, metric, params, seed)
    seconds = time.perf_counter() - start
    cost = float(cost)
    last_improved = next(generation for generation, value in log if value == log[-1][1])
    return {
        "cost": cost,
        "optimal": optimal,
        "gap_percent": (cost - optimal) / optimal * 100 if optimal else None,
        "found_optimal": abs(cost - optimal) < 1e-9,
        "last_improved_generation": last_improved,
        "evaluations_to_best": params["POP_SIZE"] + last_improved * params["NUM_OFFSPRING"],
        "sequence": "-".join(str(j) for j in sequence),
        "seconds": round(seconds, 4),
    }, log


def print_summary(runs):
    summary = runs.groupby("metric", sort=False).agg(
        optimal=("optimal", "first"),
        runs=("seed", "count"),
        found=("found_optimal", "sum"),
        cost_mean=("cost", "mean"),
        cost_var=("cost", "var"),
        cost_worst=("cost", "max"),
        gap_mean=("gap_percent", "mean"),
        gap_worst=("gap_percent", "max"),
    )
    print(summary.round(2).to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--condition", default="baseline", choices=CONDITIONS)
    parser.add_argument("--seeds", type=int, default=30)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--no-log", action="store_true")
    args = parser.parse_args()
    seeds = range(args.start, args.start + args.seeds)

    jobs = load_jobs(args.path)
    file_id = hashlib.md5(args.path.read_bytes()).hexdigest()[:8]
    optimal = load_optimal(file_id, len(jobs))
    params = CONDITIONS[args.condition]
    params_text = json.dumps(params, sort_keys=True)

    old = load_runs()
    old = old[(old["file_id"] == file_id) & (old["condition"] == args.condition)]
    if (old["params"] != params_text).any():
        raise SystemExit(f"'{args.condition}'의 설정이 전에 돌린 것과 다름: 새 조건 이름을 추가")
    done = set(zip(old["metric"], old["seed"]))

    for metric in METRICS:
        for seed in seeds:
            if (metric, seed) in done:
                continue
            key = {"data": args.path.name, "file_id": file_id, "condition": args.condition,
                   "metric": metric, "seed": seed}
            result, log = run_one(jobs, metric, params, seed, optimal[metric])
            if not args.no_log:
                append([{**key, "generation": g, "cost": float(c)} for g, c in log], LOG_PATH)
            append([{**key, **result, "params": params_text}], RUN_PATH)

    runs = load_runs()
    runs = runs[(runs["file_id"] == file_id) & (runs["condition"] == args.condition)
                & (runs["seed"].isin(seeds))]
    print(f"\n[{args.path.name}] 조건: {args.condition}, seed {seeds[0]}~{seeds[-1]} ({len(seeds)}개)")
    print_summary(runs)


if __name__ == "__main__":
    main()
