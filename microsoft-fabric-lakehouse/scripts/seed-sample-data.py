"""Generate a tiny sample claims CSV for local testing and demo uploads."""

from pathlib import Path

SAMPLE_ROWS = [
    "claim_id,policy_id,policyholder_id,provider_id,claim_date,settlement_date,claim_status,billed_amount,approved_amount,paid_amount",
    "C1001,P2001,H3001,R4001,2025-01-03,2025-01-10,paid,1500.00,1400.00,1400.00",
    "C1002,P2002,H3002,R4002,2025-01-04,2025-01-12,denied,800.00,0.00,0.00",
    "C1003,P2003,H3003,R4003,2025-01-05,2025-01-15,paid,2200.00,2100.00,2100.00",
]


def main() -> None:
    output_dir = Path(__file__).resolve().parents[1] / "sample-data"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "claims.csv"
    output_file.write_text("\n".join(SAMPLE_ROWS), encoding="utf-8")
    print(f"Sample file generated at: {output_file}")


if __name__ == "__main__":
    main()
