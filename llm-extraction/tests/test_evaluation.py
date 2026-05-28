import json

from src.evaluation import evaluate_predictions


def test_evaluate_predictions_generates_report(tmp_path):
    golden_dir = tmp_path / "golden"
    pred_dir = tmp_path / "pred"
    eval_dir = tmp_path / "eval"

    golden_dir.mkdir()
    pred_dir.mkdir()

    record = {
        "court": "S.D.N.Y.",
        "case_number": "1:23-cv-00001",
        "case_title": "Doe v. Smith",
        "filing_date": "2023-01-01",
        "status": "Open",
        "parties": [{"name": "John Doe", "role": "Plaintiff"}],
        "events": [
            {
                "date": "2023-01-02",
                "description": "Complaint filed",
                "document_number": "1",
            }
        ],
    }

    with open(golden_dir / "sample.json", "w", encoding="utf-8") as f:
        json.dump(record, f)

    with open(pred_dir / "sample.json", "w", encoding="utf-8") as f:
        json.dump(record, f)

    report = evaluate_predictions(
        golden_dir=str(golden_dir),
        prediction_dir=str(pred_dir),
        eval_output_dir=str(eval_dir),
    )

    assert report["evaluated_files"] == 1
    assert report["failure_count"] == 0
    assert report["metrics"]["scalars"]["f1"] == 1.0
    assert report["metrics"]["parties"]["f1"] == 1.0
    assert report["metrics"]["events"]["f1"] == 1.0
