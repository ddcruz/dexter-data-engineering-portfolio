from pydantic import BaseModel, Field, field_validator
from datetime import date
from typing import List, Optional


class Party(BaseModel):
    name: str
    role: str  # e.g., "Plaintiff", "Defendant"


class DocketEvent(BaseModel):
    date: date
    description: str
    document_number: Optional[str] = None


class CaseMetadata(BaseModel):
    court: str
    case_number: str
    case_title: str
    filing_date: date
    status: str
    parties: List[Party]
    events: List[DocketEvent]

    @field_validator("status")
    @classmethod
    def normalize_status(cls, v: str) -> str:
        return v.strip().title()
