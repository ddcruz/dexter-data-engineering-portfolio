from src.extraction import _parse_llm_json, extract_case_metadata
from src.models import CaseMetadata


def test_case_metadata_schema():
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
    assert case.case_number == "1:23-cv-00001"


def test_parse_llm_json_strips_markdown_fences():
    raw_response = """```json
    {
        "court": "S.D.N.Y.",
        "case_number": "1:23-cv-00001"
    }
    ```"""

    data = _parse_llm_json(raw_response)

    assert data["court"] == "S.D.N.Y."
    assert data["case_number"] == "1:23-cv-00001"


def test_extract_case_metadata_uses_llm_payload(monkeypatch):
    raw_payload = """
    {
        "court": "S.D.N.Y.",
        "case_number": "1:23-cv-00001",
        "case_title": "Doe v. Smith",
        "filing_date": "2023-01-01",
        "status": "open",
        "parties": [{"name": "John Doe", "role": "Plaintiff"}],
        "events": [
            {
                "date": "2023-01-02",
                "description": "Complaint filed",
                "document_number": "1"
            }
        ]
    }
    """

    monkeypatch.setattr("src.extraction.call_llm", lambda prompt: raw_payload)

    case = extract_case_metadata("sample docket text")

    assert case.case_title == "Doe v. Smith"
    assert case.parties[0].role == "Plaintiff"
