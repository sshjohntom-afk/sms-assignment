import numpy as np
import pandas as pd


N_JOBS = 10


def make_processing_times(rng, n, dist):
    if dist == "uniform":
        return rng.integers(1, 10, size=n)

    elif dist == "normal":
        return np.clip(np.round(rng.normal(5, 2, size=n)).astype(int), 1, None)

    else:
        raise ValueError(f"모르는 분포: {dist}")


def make_release_times(rng, n, dist):
    if dist == "set0":
        return np.zeros(n, dtype=int)
    elif dist == "uniform":
        return rng.integers(0, 10, size=n)
    else:
        raise ValueError(f"모르는 분포: {dist}")


def make_due_dates(rng, r, p, max_slack):
    return r + p + rng.integers(0, max_slack, size=len(r))


def make_weights(rng, n):
    weights = rng.integers(1, 10, size=n)
    sum_weights = np.sum(weights)
    normalized_weights = weights / sum_weights
    return normalized_weights
    

def save_jobs(r, p, d, w, path):
    df = pd.DataFrame({"출제시간": r, "소요시간": p, "제출기한": d, "성적 반영비율": w})
    df.index = [f"J{i}" for i in range(1, len(df) + 1)]
    df.T.to_csv(path, encoding="utf-8-sig")


def main():
    rng = np.random.default_rng(42)
    n = N_JOBS
    dist = "uniform"

    r = make_release_times(rng, n, dist)
    p = make_processing_times(rng, n, dist)
    d_tight = make_due_dates(rng, r, p, 10)
    w = make_weights(rng, n)
    d_loose = make_due_dates(rng, r, p, 40)

    print("출제시간:", r)
    print("소요시간:", p)
    print("제출기한 (여유 0~9):", d_tight)
    print("제출기한 (여유 0~39):", d_loose)
    print("반영비율:", w, "합:", w.sum())

    save_jobs(r, p, d_tight, w, "data/jobs_tight.csv")
    save_jobs(r, p, d_loose, w, "data/jobs_loose.csv")


if __name__ == "__main__":
    main()
