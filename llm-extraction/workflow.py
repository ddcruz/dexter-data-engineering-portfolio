import argparse
import json
from datetime import datetime
from typing import Dict, List

from src.evaluation import evaluate_predictions
from src.scrapers import NyscefScraper, PacerScraper
from src.synthetic_data import generate_synthetic_dataset


def run_workflow(args: argparse.Namespace) -> Dict[str, object]:
    summary: Dict[str, object] = {
        "started_at_utc": datetime.utcnow().isoformat() + "Z",
        "scrapes": [],
        "scrape_errors": [],
        "scrape_status": "not_requested",
        "synthetic": None,
        "evaluation": None,
    }

    if args.run_all or args.scrape:
        scrapes: List[Dict[str, str]] = []
        scrape_errors: List[Dict[str, str]] = []
        urls_requested = 0

        if args.pacer_url:
            urls_requested += 1
            pacer = PacerScraper()
            try:
                scrapes.append(
                    pacer.scrape(url=args.pacer_url, output_name=args.pacer_output)
                )
            except Exception as exc:
                scrape_errors.append(
                    {
                        "source": "pacer",
                        "url": args.pacer_url,
                        "error": str(exc),
                    }
                )

        if args.nyscef_url:
            urls_requested += 1
            nyscef = NyscefScraper()
            try:
                scrapes.append(
                    nyscef.scrape(url=args.nyscef_url, output_name=args.nyscef_output)
                )
            except Exception as exc:
                scrape_errors.append(
                    {
                        "source": "nyscef",
                        "url": args.nyscef_url,
                        "error": str(exc),
                    }
                )

        summary["scrapes"] = scrapes
        summary["scrape_errors"] = scrape_errors
        if urls_requested == 0:
            summary["scrape_status"] = "skipped_no_urls"
        elif scrapes and not scrape_errors:
            summary["scrape_status"] = "completed"
        elif scrapes and scrape_errors:
            summary["scrape_status"] = "completed_with_errors"
        else:
            summary["scrape_status"] = "failed_all"

    if args.run_all or args.synthetic:
        files = generate_synthetic_dataset(
            count=args.synthetic_count,
            prefix=args.synthetic_prefix,
            seed=args.synthetic_seed,
            write_golden_pair=args.write_golden_pair,
        )
        summary["synthetic"] = {
            "count": len(files),
            "first_file": files[0] if files else "",
            "last_file": files[-1] if files else "",
        }

    if args.run_all or args.evaluate:
        report = evaluate_predictions()
        summary["evaluation"] = {
            "evaluated_files": report["evaluated_files"],
            "failure_count": report["failure_count"],
            "report_path": report["report_path"],
        }

    summary["completed_at_utc"] = datetime.utcnow().isoformat() + "Z"
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Make-like workflow runner for scrape, synthetic generation, and evaluation"
    )
    parser.add_argument(
        "--run-all",
        action="store_true",
        help="Run scrape (when URLs are provided), synthetic generation, and evaluation",
    )

    parser.add_argument("--scrape", action="store_true", help="Run scrape step")
    parser.add_argument("--pacer-url", default="", help="PACER docket URL")
    parser.add_argument("--pacer-output", default="pacer_workflow", help="PACER output prefix")
    parser.add_argument("--nyscef-url", default="", help="NYSCEF docket URL")
    parser.add_argument(
        "--nyscef-output", default="nyscef_workflow", help="NYSCEF output prefix"
    )

    parser.add_argument("--synthetic", action="store_true", help="Run synthetic data step")
    parser.add_argument("--synthetic-count", type=int, default=25)
    parser.add_argument("--synthetic-prefix", default="workflow_case")
    parser.add_argument("--synthetic-seed", type=int, default=42)
    parser.add_argument(
        "--write-golden-pair",
        action="store_true",
        help="Also write synthetic records to data/golden",
    )

    parser.add_argument("--evaluate", action="store_true", help="Run evaluation step")

    args = parser.parse_args()

    if not any([args.run_all, args.scrape, args.synthetic, args.evaluate]):
        parser.error("Choose at least one step: --run-all, --scrape, --synthetic, or --evaluate")

    summary = run_workflow(args)
    print(json.dumps(summary, indent=2))
