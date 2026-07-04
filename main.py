from evalops.metrics import build_overall_metrics
from evalops.runner import run_dataset


def main() -> None:
    dataset_path = "datasets/sample_eval.jsonl"
    base_url = "http://localhost:8000"
    records = run_dataset(dataset_path, base_url)
    print(build_overall_metrics(records))


if __name__ == "__main__":
    main()
