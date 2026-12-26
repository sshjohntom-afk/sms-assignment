"""sms_core.py 검산 (Claude 작성): 손으로 계산한 답과 비교한다."""
from sms_core import evaluate, load_jobs

NAMES = ["Total Flowtime", "Makespan", "Total Tardiness", "Total Weighted Tardiness"]

CASES = [
    ("예시 CSV", "data/example.csv", [1, 2, 3], [22, 12, 5, 15]),
    ("출제시간이 다른 경우", "data/example2.csv", [2, 1, 3], [25, 16, 9, 11]),
]


def main():
    passed = True
    for title, path, sequence, answers in CASES:
        print(f"\n[{title}] 순서 {sequence}")
        result = evaluate(load_jobs(path), sequence)
        if result is None:
            print("  evaluate가 아직 값을 돌려주지 않음")
            passed = False
            continue
        values = list(result.values()) if isinstance(result, dict) else list(result)
        if len(values) != 4:
            print(f"  값이 4개여야 하는데 {len(values)}개임")
            passed = False
            continue
        for name, value, answer in zip(NAMES, values, answers):
            same = value == answer
            passed = passed and same
            print(f"  {'OK  ' if same else 'FAIL'} {name}: {value} (정답 {answer})")
    print("\n전체 결과:", "PASS" if passed else "FAIL")


if __name__ == "__main__":
    main()
