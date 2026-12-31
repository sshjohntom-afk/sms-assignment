"""여유시간에 따른 난이도 실험 (Claude 작성): 여유 범위를 바꿔 데이터를 만들고 처음 GA와 최종 GA를 비교한다."""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from exp_ga import CONDITIONS
from ga_core import run_ga
from generate_data import make_processing_times, make_release_times

RESULT_PATH = Path("results/difficulty.csv")
JOBS_PATH = Path("results/difficulty_jobs.csv")
N_JOBS = 10
SLACKS = [0, 10, 20, 30, 40, 60, 80]
METRICS = ["Total Tardiness", "Total Weighted Tardiness"]
GA_CONDITIONS = {"baseline": CONDITIONS["baseline"], "final": CONDITIONS["seq_mut10"]}


def make_jobs(data_seed):
    rng = np.random.default_rng(data_seed)
    r = make_release_times(rng, N_JOBS, "uniform")
    p = make_processing_times(rng, N_JOBS, "uniform")
    w = rng.integers(1, 10, size=N_JOBS)
    ratio = rng.random(N_JOBS)
    return {
        slack: [
            {"release_time": int(r[i]), "processing_time": int(p[i]),
             "due_date": int(r[i] + p[i] + ratio[i] * slack), "weight": int(w[i])}
            for i in range(N_JOBS)
        ]
        for slack in SLACKS
    }


def solve_exact(jobs, metric):
    """끝낸 job 묶음과 현재 시각마다 (최소 지각, 순서의 수)만 기억하는 동적 계획법."""
    weights = [job["weight"] if metric == "Total Weighted Tardiness" else 1 for job in jobs]
    layer = {(0, 0): (0, 1)}
    for _ in jobs:
        following = {}
        for (done, now), (cost, count) in layer.items():
            for i, job in enumerate(jobs):
                if done >> i & 1:
                    continue
                finish = max(now, job["release_time"]) + job["processing_time"]
                new_cost = cost + weights[i] * max(0, finish - job["due_date"])
                key = (done | 1 << i, finish)
                old = following.get(key)
                if old is None or new_cost < old[0]:
                    following[key] = (new_cost, count)
                elif new_cost == old[0]:
                    following[key] = (new_cost, old[1] + count)
        layer = following
    best = min(cost for cost, _ in layer.values())
    return best, sum(count for cost, count in layer.values() if cost == best)


def load_done():
    if not RESULT_PATH.exists():
        return set()
    df = pd.read_csv(RESULT_PATH)
    return set(zip(df["data_seed"], df["slack"], df["metric"], df["condition"], df["runs"]))


def append(rows, path):
    pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)


def print_summary(runs):
    df = pd.read_csv(RESULT_PATH)
    df = df[df["runs"] == runs]
    df["found_percent"] = df["found"] / df["runs"] * 100
    for metric in METRICS:
        part = df[df["metric"] == metric]
        first = part[part["condition"] == "baseline"].groupby("slack")
        table = pd.DataFrame({
            "datasets": first.size(),
            "optimal_mean": first["optimal"].mean(),
            "zero_optimal": first["optimal"].agg(lambda s: (s == 0).sum()),
            "count_median": first["optimal_count"].median(),
        })
        for condition in GA_CONDITIONS:
            table[f"{condition}_found_%"] = (
                part[part["condition"] == condition].groupby("slack")["found_percent"].mean())
        print(f"\n[{metric}]")
        print(table.round(1).to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets", type=int, default=20)
    parser.add_argument("--seeds", type=int, default=30)
    parser.add_argument("--first", type=int, default=0)
    args = parser.parse_args()

    done = load_done()
    start = time.perf_counter()
    for data_seed in range(args.first, args.first + args.datasets):
        for slack, jobs in make_jobs(data_seed).items():
            rows = []
            for metric in METRICS:
                optimal, optimal_count = solve_exact(jobs, metric)
                for condition, params in GA_CONDITIONS.items():
                    if (data_seed, slack, metric, condition, args.seeds) in done:
                        continue
                    costs = [run_ga(jobs, metric, params, seed)[1] for seed in range(args.seeds)]
                    rows.append({
                        "data_seed": data_seed, "slack": slack, "metric": metric,
                        "condition": condition, "runs": args.seeds, "optimal": optimal,
                        "optimal_count": optimal_count,
                        "found": sum(cost == optimal for cost in costs),
                        "mean_difference": sum(costs) / len(costs) - optimal,
                        "worst": max(costs),
                    })
            if rows:
                append(rows, RESULT_PATH)
                append([{"data_seed": data_seed, "slack": slack, "job_id": i, **job}
                        for i, job in enumerate(jobs, 1)], JOBS_PATH)
        print(f"데이터 {data_seed} 끝 ({time.perf_counter() - start:.0f}초)", flush=True)
    print_summary(args.seeds)


if __name__ == "__main__":
    main()
