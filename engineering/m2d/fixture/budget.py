"""Summarize nonbinding fixture costs in USD. No order or quote is generated."""
import csv
from decimal import Decimal
from pathlib import Path
p=Path(__file__).resolve().with_name("costs.csv")
with p.open() as f:rows=list(csv.DictReader(f))
for name,subset in (("Published component lines",rows[:6]),("All materials and instrumentation",rows[:10]),("First static fixture campaign",rows)):
    amounts=[sum(Decimal(r["qty"])*Decimal(r[k]) for r in subset) for k in ("unit_low_USD","unit_high_USD")]
    print(f"{name}: ${amounts[0]:,.2f} to ${amounts[1]:,.2f}")
