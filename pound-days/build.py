"""Generate a self-contained research explorer from the locked extract."""

import json
import sys
from pathlib import Path

from figure import render
from study import run


def build():
    stats, rows = run()
    sys.path.insert(0, str(Path("..").resolve()))
    from links import join

    shared = join(Path(".."))
    render(next(r for r in rows if r["id"] == "116557"))
    fields = [
        "id",
        "company",
        "name",
        "start",
        "end",
        "days",
        "early",
        "middle",
        "tail",
        "p30",
        "p60",
        "p61",
        "floor_days",
        "gap_days",
        "size_floor",
    ]
    data = [[r[k] for k in fields] + [r["id"] in shared] for r in rows]
    blob = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    template = Path("template.html").read_text(encoding="utf8")
    if (
        stats["all"]["ten"] != 41
        or stats["all"]["n"] != 14863
        or stats["repeat_companies"] != 7
        or stats["all"]["survive_5pct"] != 29
    ):
        raise ValueError("Update editorial analysis for a changed dataset")
    Path("../docs/pound-days/index.html").write_text(
        template.replace("@@DATA@@", blob), encoding="utf8"
    )


if __name__ == "__main__":
    build()
