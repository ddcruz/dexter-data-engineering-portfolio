import json
import re
from typing import Any, Dict
from .providers import run_llm_json_completion
from .models import CaseMetadata


PROMPT_TEMPLATE = """
You are a legal docket extraction assistant.

Extract the following fields from the docket text below and return ONLY valid JSON.
Do not wrap the response in markdown fences or include any commentary.
- court (string)
- case_number (string)
- case_title (string)
- filing_date (YYYY-MM-DD)
- status (string)
- parties: list of {{ name, role }}
- events: list of {{ date (YYYY-MM-DD), description, document_number (optional) }}

Docket text:
\"\"\"{docket_text}\"\"\"
"""


def call_llm(prompt: str) -> str:
    return run_llm_json_completion(prompt)


def _parse_llm_json(raw_response: str) -> Dict[str, Any]:
    cleaned = raw_response.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def extract_case_metadata(docket_text: str) -> CaseMetadata:
    prompt = PROMPT_TEMPLATE.format(docket_text=docket_text[:15000])
    raw_response = call_llm(prompt)

    data = _parse_llm_json(raw_response)
    return CaseMetadata(**data)
