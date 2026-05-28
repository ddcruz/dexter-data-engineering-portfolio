from src.evaluation import evaluate_predictions


if __name__ == "__main__":
    report = evaluate_predictions()
    print(f"Evaluated files: {report['evaluated_files']}")
    print(f"Failure count: {report['failure_count']}")
    print(f"Report path: {report['report_path']}")
