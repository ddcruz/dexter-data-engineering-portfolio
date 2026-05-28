from argparse import Namespace

from workflow import run_workflow


def test_workflow_runs_synthetic_and_eval(monkeypatch):
    monkeypatch.setattr(
        "workflow.generate_synthetic_dataset",
        lambda **kwargs: ["/tmp/a.json", "/tmp/b.json"],
    )
    monkeypatch.setattr(
        "workflow.evaluate_predictions",
        lambda: {
            "evaluated_files": 2,
            "failure_count": 0,
            "report_path": "data/eval/report.json",
        },
    )

    args = Namespace(
        run_all=False,
        scrape=False,
        pacer_url="",
        pacer_output="pacer_workflow",
        nyscef_url="",
        nyscef_output="nyscef_workflow",
        synthetic=True,
        synthetic_count=2,
        synthetic_prefix="wf_case",
        synthetic_seed=42,
        write_golden_pair=False,
        evaluate=True,
    )

    summary = run_workflow(args)

    assert summary["synthetic"]["count"] == 2
    assert summary["evaluation"]["failure_count"] == 0


def test_workflow_run_all_skips_scrape_when_urls_missing(monkeypatch):
    monkeypatch.setattr(
        "workflow.generate_synthetic_dataset",
        lambda **kwargs: ["/tmp/a.json"],
    )
    monkeypatch.setattr(
        "workflow.evaluate_predictions",
        lambda: {
            "evaluated_files": 1,
            "failure_count": 0,
            "report_path": "data/eval/report.json",
        },
    )

    args = Namespace(
        run_all=True,
        scrape=False,
        pacer_url="",
        pacer_output="pacer_workflow",
        nyscef_url="",
        nyscef_output="nyscef_workflow",
        synthetic=False,
        synthetic_count=1,
        synthetic_prefix="wf_case",
        synthetic_seed=42,
        write_golden_pair=False,
        evaluate=False,
    )

    summary = run_workflow(args)

    assert summary["scrape_status"] == "skipped_no_urls"
    assert summary["scrapes"] == []


def test_workflow_run_all_continues_when_scrape_fails(monkeypatch):
    class FailingPacer:
        def scrape(self, url, output_name):
            raise RuntimeError("pacer scrape request failed")

    monkeypatch.setattr("workflow.PacerScraper", lambda: FailingPacer())
    monkeypatch.setattr(
        "workflow.generate_synthetic_dataset",
        lambda **kwargs: ["/tmp/a.json"],
    )
    monkeypatch.setattr(
        "workflow.evaluate_predictions",
        lambda: {
            "evaluated_files": 1,
            "failure_count": 0,
            "report_path": "data/eval/report.json",
        },
    )

    args = Namespace(
        run_all=True,
        scrape=False,
        pacer_url="https://example.com/pacer-docket",
        pacer_output="pacer_workflow",
        nyscef_url="",
        nyscef_output="nyscef_workflow",
        synthetic=False,
        synthetic_count=1,
        synthetic_prefix="wf_case",
        synthetic_seed=42,
        write_golden_pair=False,
        evaluate=False,
    )

    summary = run_workflow(args)

    assert summary["scrape_status"] == "failed_all"
    assert len(summary["scrape_errors"]) == 1
    assert summary["synthetic"]["count"] == 1
    assert summary["evaluation"]["failure_count"] == 0
