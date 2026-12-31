import pandas as pd


def load_jobs(path):
    df = pd.read_csv(path, index_col=0)
    if "출제시간" in df.index:
        df = df.T
        df = df.rename(columns={
            "출제시간": "release_time",
            "소요시간": "processing_time",
            "제출기한": "due_date",
            "성적 반영비율": "weight"
        })
    jobs = []
    for _, row in df.iterrows():
        job = {
            "release_time": row["release_time"],
            "processing_time": row["processing_time"],
            "due_date": row["due_date"],
            "weight": row["weight"]
        }
        jobs.append(job)
    return jobs


def build_schedule(jobs, sequence):
    schedule = []
    current_time = 0
    for job_index in sequence:
        job = jobs[job_index - 1]  # Assuming sequence is 1-based index
        start_time = max(current_time, job["release_time"])
        finish_time = start_time + job["processing_time"]
        schedule.append({
            "job_index": job_index,
            "release_time": job["release_time"],
            "start_time": start_time,
            "finish_time": finish_time,
            "due_date": job["due_date"],
            "weight": job["weight"]
        })
        current_time = finish_time
    return schedule


def evaluate(jobs, sequence):
    schedule = build_schedule(jobs, sequence)
    total_flowtime = sum(job["finish_time"] - job["release_time"] for job in schedule)
    makespan = schedule[-1]["finish_time"] if schedule else 0
    total_tardiness = sum(max(0, job["finish_time"] - job["due_date"]) for job in schedule)
    total_weighted_tardiness = sum(job["weight"] * max(0, job["finish_time"] - job["due_date"]) for job in schedule)

    return {
        "Total Flowtime": total_flowtime,
        "Makespan": makespan,
        "Total Tardiness": total_tardiness,
        "Total Weighted Tardiness": total_weighted_tardiness
    }


def main():
    sequence = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]  # Example sequence
    print("순서:", sequence)
    for path in ["data/jobs_tight.csv", "data/jobs_loose.csv"]:
        jobs = load_jobs(path)
        evaluation_results = evaluate(jobs, sequence)
        print(f"\n[{path}]")
        for metric, value in evaluation_results.items():
            print(f"{metric}: {value:.2f}")


if __name__ == "__main__":
    main()
