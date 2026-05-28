from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Set, Tuple

from .config import EVAL_DATA_DIR, GOLDEN_DATA_DIR, PROCESSED_DATA_DIR


@dataclass
class EvalCounts:
    true_positive: int = 0
    false_positive: int = 0
    false_negative: int = 0

    def precision(self) -> float:
        denominator = self.true_positive + self.false_positive
        if denominator == 0:
            return 1.0
        return self.true_positive / denominator

    def recall(self) -> float:
        denominator = self.true_positive + self.false_negative
        if denominator == 0:
            return 1.0
        return self.true_positive / denominator

    def f1(self) -> float:
        p = self.precision()
        r = self.recall()
        if p + r == 0:
            return 0.0
        return 2 * p * r / (p + r)


def _norm(value: object) -> str:
    return str(value).strip().lower()


def _scalar_pairs(record: Dict[str, object]) -> Set[Tuple[str, str]]:
    fields = ["court", "case_number", "case_title", "filing_date", "status"]
    return {(field, _norm(record.get(field, ""))) for field in fields}


def _party_pairs(record: Dict[str, object]) -> Set[Tuple[str, str]]:
    pairs = set()
    for party in record.get("parties", []):
        if not isinstance(party, dict):
            continue
        pairs.add((_norm(party.get("name", "")), _norm(party.get("role", ""))))
    return pairs


def _event_pairs(record: Dict[str, object]) -> Set[Tuple[str, str, str]]:
    pairs = set()
    for event in record.get("events", []):
        if not isinstance(event, dict):
            continue
        pairs.add(
            (
                _norm(event.get("date", "")),
                _norm(event.get("description", "")),
                _norm(event.get("document_number", "")),
            )
        )
    return pairs


def _update_counts(pred_set: Set, gold_set: Set, counts: EvalCounts) -> None:
    counts.true_positive += len(pred_set & gold_set)
    counts.false_positive += len(pred_set - gold_set)
    counts.false_negative += len(gold_set - pred_set)


def evaluate_predictions(
    golden_dir: str = GOLDEN_DATA_DIR,
    prediction_dir: str = PROCESSED_DATA_DIR,
    eval_output_dir: str = EVAL_DATA_DIR,
) -> Dict[str, object]:
    os.makedirs(eval_output_dir, exist_ok=True)

    scalar_counts = EvalCounts()
    party_counts = EvalCounts()
    event_counts = EvalCounts()

    failures: List[Dict[str, str]] = []
    evaluated_files = 0

    for file_name in sorted(os.listdir(golden_dir)):
        if not file_name.lower().endswith(".json"):
            continue

        golden_path = os.path.join(golden_dir, file_name)
        pred_path = os.path.join(prediction_dir, file_name)

        if not os.path.exists(pred_path):
            failures.append(
                {
                    "file": file_name,
                    "reason": "missing_prediction",
                }
            )
            continue

        try:
            with open(golden_path, "r", encoding="utf-8") as f:
                gold = json.load(f)
            with open(pred_path, "r", encoding="utf-8") as f:
                pred = json.load(f)
        except json.JSONDecodeError:
            failures.append(
                {
                    "file": file_name,
                    "reason": "invalid_json",
                }
            )
            continue

        evaluated_files += 1

        _update_counts(_scalar_pairs(pred), _scalar_pairs(gold), scalar_counts)
        _update_counts(_party_pairs(pred), _party_pairs(gold), party_counts)
        _update_counts(_event_pairs(pred), _event_pairs(gold), event_counts)

    report = {
        "timestamp_utc": datetime.utcnow().isoformat() + "Z",
        "evaluated_files": evaluated_files,
        "failure_count": len(failures),
        "failures": failures,
        "metrics": {
            "scalars": {
                "precision": scalar_counts.precision(),
                "recall": scalar_counts.recall(),
                "f1": scalar_counts.f1(),
            },
            "parties": {
                "precision": party_counts.precision(),
                "recall": party_counts.recall(),
                "f1": party_counts.f1(),
            },
            "events": {
                "precision": event_counts.precision(),
                "recall": event_counts.recall(),
                "f1": event_counts.f1(),
            },
        },
    }

    output_path = os.path.join(
        eval_output_dir,
        f"eval_report_{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.json",
    )
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    report["report_path"] = output_path
    return report
