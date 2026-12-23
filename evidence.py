import json
from pathlib import Path
from attrition import research, table


def extension():
    result = research()
    Path("research.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    columns = ["Window", "Missing", "Low", "High"]
    thead = "".join(f"<th>{c}</th>" for c in columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
        for row in table(result)
    )
    return f"""<section id="evidence" style="margin:32px 0;padding:22px 0;border-top:2px solid">
    <small>Research note · fixed inputs</small><h2>Could missing reports reverse the result?</h2>
    <p style="margin:12px 0">Gain in percentage points of mean absolute error from using prior payment values in place of counts. Both limits allow every missing share to range from 0 to 100%. ¹The last two rows split the 2026 comparison by presence in the first half of 2025.</p>
    <div style="overflow:auto"><table style="width:100%;font-size:clamp(12px,2vw,16px)"><thead><tr>{thead}</tr></thead><tbody>{rows}</tbody></table></div>
    <p style="margin-top:14px"><a href="https://github.com/mehdipanjwani7-glitch/invoice-exposure/blob/main/RESEARCH.md">Read the method and limitations ↗</a></p></section>"""
