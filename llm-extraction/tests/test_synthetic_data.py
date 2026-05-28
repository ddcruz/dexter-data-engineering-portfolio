import json

from src.synthetic_data import generate_synthetic_dataset


def test_generate_synthetic_dataset_writes_files(tmp_path):
    synthetic_dir = tmp_path / "synthetic"
    golden_dir = tmp_path / "golden"

    files = generate_synthetic_dataset(
        count=3,
        prefix="fixture_case",
        seed=7,
        output_dir=str(synthetic_dir),
        write_golden_pair=True,
        golden_dir=str(golden_dir),
    )

    assert len(files) == 3

    sample_path = synthetic_dir / "fixture_case_0001.json"
    assert sample_path.exists()
    assert (golden_dir / "fixture_case_0001.json").exists()

    payload = json.loads(sample_path.read_text(encoding="utf-8"))
    assert payload["court"]
    assert payload["case_number"]
    assert payload["parties"]
    assert payload["events"]
