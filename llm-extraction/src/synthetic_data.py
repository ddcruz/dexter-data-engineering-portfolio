from __future__ import annotations

import json
import os
import random
from datetime import date, timedelta
from typing import Dict, List

from .config import GOLDEN_DATA_DIR, SYNTHETIC_DATA_DIR


COURTS = [
    "S.D.N.Y.",
    "E.D.N.Y.",
    "N.D. Cal.",
    "N.Y. Supreme Court",
]

STATUSES = ["Open", "Closed", "Stayed", "Pending Settlement"]

PLAINTIFF_LAST_NAMES = ["Doe", "Miller", "Patel", "Nguyen", "Garcia"]
DEFENDANT_LAST_NAMES = ["Acme", "Globex", "Initech", "Hooli", "Wayne"]

EVENT_TEMPLATES = [
    "Complaint filed",
    "Summons issued",
    "Answer filed",
    "Scheduling order entered",
    "Motion hearing held",
]


def _random_date(rng: random.Random, start_year: int = 2021, end_year: int = 2025) -> date:
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta_days = (end - start).days
    return start + timedelta(days=rng.randint(0, delta_days))


def generate_synthetic_case(case_id: int, rng: random.Random) -> Dict[str, object]:
    filing_date = _random_date(rng)
    event_count = rng.randint(2, 5)

    plaintiff = f"Alex {rng.choice(PLAINTIFF_LAST_NAMES)}"
    defendant = f"{rng.choice(DEFENDANT_LAST_NAMES)} Corp"

    events: List[Dict[str, object]] = []
    for idx in range(event_count):
        event_date = filing_date + timedelta(days=idx * rng.randint(1, 15))
        events.append(
            {
                "date": event_date.isoformat(),
                "description": rng.choice(EVENT_TEMPLATES),
                "document_number": str(idx + 1),
            }
        )

    court = rng.choice(COURTS)
    case_number = f"{rng.randint(1, 9)}:{rng.randint(20, 26)}-cv-{case_id:05d}"

    return {
        "court": court,
        "case_number": case_number,
        "case_title": f"{plaintiff} v. {defendant}",
        "filing_date": filing_date.isoformat(),
        "status": rng.choice(STATUSES),
        "parties": [
            {"name": plaintiff, "role": "Plaintiff"},
            {"name": defendant, "role": "Defendant"},
        ],
        "events": events,
    }


def generate_synthetic_dataset(
    count: int,
    prefix: str = "synthetic_case",
    seed: int = 42,
    output_dir: str = SYNTHETIC_DATA_DIR,
    write_golden_pair: bool = False,
    golden_dir: str = GOLDEN_DATA_DIR,
) -> List[str]:
    if count <= 0:
        raise ValueError("count must be positive")

    rng = random.Random(seed)
    os.makedirs(output_dir, exist_ok=True)
    if write_golden_pair:
        os.makedirs(golden_dir, exist_ok=True)

    written_files: List[str] = []

    for i in range(1, count + 1):
        record = generate_synthetic_case(case_id=i, rng=rng)
        file_name = f"{prefix}_{i:04d}.json"
        out_path = os.path.join(output_dir, file_name)

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)

        if write_golden_pair:
            golden_path = os.path.join(golden_dir, file_name)
            with open(golden_path, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2)

        written_files.append(out_path)

    return written_files
