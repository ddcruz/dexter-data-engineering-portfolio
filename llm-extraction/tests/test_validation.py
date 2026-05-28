import pytest

from src.models import CaseMetadata
from src.validation import validate_case, validate_temporal_consistency


def test_validate_case_accepts_consistent_metadata():
    case = CaseMetadata(
        court="S.D.N.Y.",
        case_number="1:23-cv-00001",
        case_title="Doe v. Smith",
        filing_date="2023-01-01",
        status="open",
        parties=[{"name": "John Doe", "role": "Plaintiff"}],
        events=[
            {
                "date": "2023-01-02",
                "description": "Complaint filed",
                "document_number": "1",
            }
        ],
    )

    validate_case(case)


def test_validate_case_rejects_missing_parties():
    case = CaseMetadata(
        court="S.D.N.Y.",
        case_number="1:23-cv-00001",
        case_title="Doe v. Smith",
        filing_date="2023-01-01",
        status="open",
        parties=[],
        events=[],
    )

    with pytest.raises(ValueError, match="No parties extracted"):
        validate_case(case)


def test_validate_temporal_consistency_rejects_pre_filing_event():
    case = CaseMetadata(
        court="S.D.N.Y.",
        case_number="1:23-cv-00001",
        case_title="Doe v. Smith",
        filing_date="2023-01-01",
        status="open",
        parties=[{"name": "John Doe", "role": "Plaintiff"}],
        events=[
            {
                "date": "2022-12-31",
                "description": "Draft complaint",
                "document_number": None,
            }
        ],
    )

    with pytest.raises(ValueError, match="precedes filing date"):
        validate_temporal_consistency(case)