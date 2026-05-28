import argparse

from src.synthetic_data import generate_synthetic_dataset


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate synthetic legal extraction records for prompt tuning"
    )
    parser.add_argument("--count", type=int, default=25, help="Number of records")
    parser.add_argument("--prefix", default="synthetic_case", help="Output prefix")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed")
    parser.add_argument(
        "--write-golden-pair",
        action="store_true",
        help="Also write identical fixtures under data/golden",
    )
    args = parser.parse_args()

    files = generate_synthetic_dataset(
        count=args.count,
        prefix=args.prefix,
        seed=args.seed,
        write_golden_pair=args.write_golden_pair,
    )

    print(f"Generated {len(files)} synthetic records")
