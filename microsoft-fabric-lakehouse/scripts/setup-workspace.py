"""Setup notes helper for portfolio project.

This script does not call Fabric APIs directly. It provides a checklist
that can be run locally to verify that required project artifacts exist.
"""

from pathlib import Path

REQUIRED_PATHS = [
    "fabric-resources/notebooks/01-ingest-bronze.py",
    "fabric-resources/notebooks/02-transform-silver.py",
    "fabric-resources/notebooks/03-aggregate-gold.py",
    "fabric-resources/pipelines/master-orchestration-pipeline.json",
    "warehouse/dim_tables.sql",
    "warehouse/fct_tables.sql",
    "tests/bronze_validation.sql",
    "tests/silver_validation.sql",
    "tests/gold_validation.sql",
]


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    missing = [path for path in REQUIRED_PATHS if not (repo_root / path).exists()]

    if missing:
        print("Missing required project files:")
        for item in missing:
            print(f"- {item}")
        raise SystemExit(1)

    print("All required project artifacts exist.")


if __name__ == "__main__":
    main()
