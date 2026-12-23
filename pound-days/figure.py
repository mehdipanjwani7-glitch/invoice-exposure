"""An accessible figure for the featured public filing."""

from pathlib import Path


def render(r):
    total = r["early"] + r["middle"] + r["tail"]
    counts = [r["p30"], r["p60"], r["p61"]]
    amounts = [r[k] * 100 / total for k in ("early", "middle", "tail")]
    parts = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 375" role="img" aria-labelledby="t d">
<title id="t">Payment count and value in report {r["id"]}</title>
<desc id="d">{counts[2]}% of payments accounted for {amounts[2]:.2f}% of total value after 60 days.</desc>
<rect width="960" height="375" fill="#f8f6ef"/>
<g font-family="Arial,sans-serif" fill="#142e31">
<text x="42" y="44" font-size="16" letter-spacing="2">POUND DAYS   /   REPORT {r["id"]}   /   FEB–JUL 2026</text>
<text x="42" y="103" font-size="42" font-family="Georgia,serif">{r["days"]} days per payment. At least {r["floor_days"]:.2f} per pound.</text>"""
    ]
    colours = ["#006961", "#daa240", "#aa3f24"]
    for label, values, y in [("Count", counts, 146), ("Value", amounts, 216)]:
        parts.append(f'<text x="42" y="{y + 26}" font-size="23">{label}</text>')
        left = 140
        for pct, color in zip(values, colours):
            parts.append(
                f'<rect x="{left:.3f}" y="{y}" width="{6 * pct:.3f}" height="38" fill="{color}"/>'
            )
            left += 6 * pct
        parts.append(
            f'<text x="915" y="{y + 26}" font-size="22" text-anchor="end">{values[2]:g}% at 61+</text>'
            if label == "Count"
            else f'<text x="915" y="{y + 26}" font-size="22" text-anchor="end">{values[2]:.2f}% at 61+</text>'
        )
    for x, label, col in zip(
        [140, 361, 568], ["0–30 days", "31–60 days", "61+ days"], colours
    ):
        parts.append(
            f'<rect x="{x}" y="297" width="18" height="18" fill="{col}"/><text x="{x + 28}" y="313" font-size="19">{label}</text>'
        )
    parts.append(
        '<text x="42" y="353" font-size="15">Palo Alto Networks (UK) Limited   /   DBT payment practices register   /   Muhammad Mehdi</text></g></svg>'
    )
    Path("../docs/pound-days/figure.svg").write_text("\n".join(parts) + "\n", encoding="utf8")
