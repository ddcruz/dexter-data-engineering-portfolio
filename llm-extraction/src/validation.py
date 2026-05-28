from datetime import date
from .models import CaseMetadata


def validate_temporal_consistency(case: CaseMetadata) -> None:
    for event in case.events:
        if event.date < case.filing_date:
            raise ValueError(
                f"Event date {event.date} precedes filing date {case.filing_date}"
            )


def validate_case(case: CaseMetadata) -> None:
    if not case.parties:
        raise ValueError("No parties extracted")

    validate_temporal_consistency(case)
