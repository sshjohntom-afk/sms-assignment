# Single Machine Scheduling: 데이터 생성과 성능지표 계산

기계 1대로 여러 job을 처리할 때, 작업 순서에 따라 성능지표가 어떻게 달라지는지 계산하는 과제입니다.

이번 범위는 Part A(데이터 생성)와 Part B의 성능지표 계산까지입니다.

## 실행 방법

```bash
conda create -n sms python=3.12
conda activate sms
pip install numpy pandas matplotlib ipykernel
```

```bash
python generate_data.py
python check_example.py
python sms_core.py
```

| 파일 | 내용 |
|---|---|
| `generate_data.py` | job 데이터를 만들어 `data/jobs.csv`로 저장 |
| `sms_core.py` | CSV와 작업 순서를 받아 성능지표 4개 계산 |
| `check_example.py` | 손으로 계산한 답과 비교 |
| `practice.ipynb` | 난수 뽑기 연습용 |

## 실험 설정

| 항목 | 값 |
|---|---|
| job 수 | 10 |
| seed | (정한 뒤 적기) |
| 소요시간 | (정한 뒤 적기) |
| 출제시간 | (정한 뒤 적기) |
| 제출기한 | (정한 뒤 적기) |
| 성적 반영비율 | (정한 뒤 적기) |
