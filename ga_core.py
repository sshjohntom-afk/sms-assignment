import random

from sms_core import evaluate, load_jobs


PARAMS = {
    "POP_SIZE": 50,
    "NUM_OFFSPRING": 20,
    "SELECTION_PRESS": 5,
    "MUT_RATE": 0.1,
    "GENERATIONS": 100,
}

FINAL_PARAMS = dict(PARAMS, MUT_METHOD="insertion", DUP_KEY="sequence", MUT_RATE=1.0)


def get_cost(jobs, sequence, metric):
    score = evaluate(jobs, sequence)
    return score[metric]


def make_population(rng, jobs, metric, params):
    population = []
    for _ in range(params["POP_SIZE"]):
        sequence = list(range(1, len(jobs) + 1))
        rng.shuffle(sequence)
        population.append((sequence, get_cost(jobs, sequence, metric)))
    return population


def select_parent(rng, population, params):
    selected = rng.sample(population, params["SELECTION_PRESS"])
    selected.sort(key=lambda x: x[1])
    return selected[0][0]


def crossover(rng, mom, dad):
    n = len(mom)
    a, b = rng.sample(range(n), 2)
    start, end = min(a, b), max(a, b)

    child = [None] * n
    for i in range(start, end + 1):
        child[i] = mom[i]

    for i in range(start, end + 1):
        job = dad[i]
        if job in child:
            continue
        pos = i
        while start <= pos <= end:
            blocker = mom[pos]
            pos = dad.index(blocker)
        child[pos] = job

    for i in range(n):
        if child[i] is None:
            child[i] = dad[i]

    return child


def mutate(rng, sequence, method):
    a, b = sorted(rng.sample(range(len(sequence)), 2))
    if method == "inversion":
        sequence[a:b+1] = sequence[a:b+1][::-1]
    elif method == "swap":
        sequence[a], sequence[b] = sequence[b], sequence[a]
    elif method == "insertion":
        if rng.random() < 0.5:
            a, b = b, a
        job = sequence.pop(b)
        sequence.insert(a, job)
    return sequence


def replace(population, offsprings, params):
    merged = sorted(population + offsprings, key=lambda x: x[1])

    unique, dups, seen = [], [], set()
    for sequence, cost in merged:
        if params.get("DUP_KEY", "cost") == "sequence":
            key = tuple(sequence)
        else:
            key = round(cost, 6)
        if key in seen:
            dups.append((sequence, cost))
        else:
            seen.add(key)
            unique.append((sequence, cost))

    return (unique + dups)[:params["POP_SIZE"]]


def run_ga(jobs, metric, params, seed):
    rng = random.Random(seed)
    population = make_population(rng, jobs, metric, params)
    population.sort(key=lambda x: x[1])
    log = [(0, population[0][1])]

    for generation in range(1, params["GENERATIONS"] + 1):
        offsprings = []
        for _ in range(params["NUM_OFFSPRING"]):
            mom = select_parent(rng, population, params)
            dad = select_parent(rng, population, params)
            child = crossover(rng, mom, dad)
            if rng.random() < params["MUT_RATE"]:
                child = mutate(rng, child, params.get("MUT_METHOD", "inversion"))
            offsprings.append((child, get_cost(jobs, child, metric)))

        population = replace(population, offsprings, params)
        log.append((generation, population[0][1]))

    best_sequence, best_cost = population[0]
    return best_sequence, best_cost, log


def main():
    for path in ["data/jobs_10_seed20.csv"]:
        jobs = load_jobs(path)
        for metric in ["Total Flowtime", "Makespan", "Total Tardiness", "Total Weighted Tardiness"]:
            best_sequence, best_cost, log = run_ga(jobs, metric, FINAL_PARAMS, seed=42)
            print(f"\n[{path}] - {metric}")
            print(f"Best Sequence: {best_sequence}")
            print(f"Best Cost: {best_cost:.2f}")
            print("Log:")
            previous = None
            for generation, cost in log:
                if cost != previous:
                    print(f"Generation {generation}: Cost {cost:.2f}")
                    previous = cost


if __name__ == "__main__":
    main()
