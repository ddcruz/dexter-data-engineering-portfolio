import os
import json
from datetime import datetime
from .ingestion import list_raw_pdfs, pdf_to_text
from .extraction import extract_case_metadata
from .validation import validate_case
from .config import PROCESSED_DATA_DIR, LOG_DIR
from .semantic_index import maybe_index_case


def run_pipeline() -> None:
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)

    for pdf_path in list_raw_pdfs():
        docket_text = pdf_to_text(pdf_path)

        try:
            case = extract_case_metadata(docket_text)
            validate_case(case)

            out_name = os.path.splitext(os.path.basename(pdf_path))[0] + ".json"
            out_path = os.path.join(PROCESSED_DATA_DIR, out_name)

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(case.model_dump_json(indent=2))

            maybe_index_case(case=case, source_id=out_name)

        except Exception as e:
            log_path = os.path.join(
                LOG_DIR,
                f"error_{datetime.utcnow().isoformat().replace(':', '-')}.log",
            )
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(f"PDF: {pdf_path}\nError: {e}\n")


if __name__ == "__main__":
    run_pipeline()
