import numpy as np
from itertools import permutations

from sms_core import evaluate, load_jobs


def find_best(jobs):
    best_score = {"Total Flowtime": float("inf"), "Makespan": float("inf"), 
                  "Total Tardiness": float("inf"), "Total Weighted Tardiness": float("inf")}
    best_permutation = {"Total Flowtime": None, "Makespan": None, 
                        "Total Tardiness": None, "Total Weighted Tardiness": None}
    list_jobs = list(range(1, len(jobs) + 1))
    best_count = {"Total Flowtime": 0, "Makespan": 0,
                  "Total Tardiness": 0, "Total Weighted Tardiness": 0}

    for perm in permutations(list_jobs):
        score = evaluate(jobs, perm)
        for metric in best_score.keys():
            if score[metric] < best_score[metric]:
                best_score[metric] = score[metric]
                best_permutation[metric] = perm
                best_count[metric] = 1

            elif score[metric] == best_score[metric]:
                best_count[metric] += 1

            else:
                pass

    return best_permutation, best_score, best_count


def print_best(best_permutation, best_score, best_count):
    print("Best Permutations:")
    for metric, perm in best_permutation.items():
        print(f"{metric}: {perm}")

    print("\nBest Scores:")
    for metric, value in best_score.items():
        print(f"{metric}: {value:.2f}")

    print("\nBest Counts:")
    for metric, count in best_count.items():
        print(f"{metric}: {count}")
          

def main():
    for path in ["data/example.csv"]:
        jobs = load_jobs(path)
        best_permutation, best_score, best_count = find_best(jobs)
        print(f"\n[{path}]")
        print_best(best_permutation, best_score, best_count)


if __name__ == "__main__":
    main()
