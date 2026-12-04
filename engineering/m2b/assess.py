"""Check aggregate M2b walk-and-stop evidence. Requires Python 3 and no packages."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def passes_walk(record):
    return (
        record["alternating"]
        and record["placements"] == record["commanded_placements"]
        and record["stopped"]
        and record["terminal_drift_m"] < 0.020
        and min(record["terminal_sole_force_N"]) > 0.25 * record["gross_kg"] * 9.81
        and record["other_ground_contacts"] == 0
        and record["max_self_contact_N"] <= 1.0
    )

def main():
    records = json.loads((ROOT / "scenarios.json").read_text())
    for record in records:
        passed = passes_walk(record)
        if passed != record["expected_pass"]:
            raise ValueError(f"Unexpected gate result for {record['scenario']}")
        status = "PASS" if passed else "FAIL"
        print(f"{status:4s}  {record['scenario']:28s}  "
              f"{record['placements']:2d} placements  {record['forward_m']:+.3f} m")
    print(f"Checked {len(records)} aggregate records.")

if __name__ == "__main__":
    main()
