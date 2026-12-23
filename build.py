"""Generate a self-contained browser edition with no external runtime."""

import json
import subprocess
import sys
from links import join
from evidence import extension
from pathlib import Path

from study import run


def build():
    frames, stats = run()
    subprocess.run([sys.executable, "build.py"], cwd="pound-days", check=True)
    shared = join()
    _, prior, actual = frames.values()
    cases = [
        [number, prior[number], actual[number]]
        for number in sorted(prior.keys() & actual.keys())
    ]
    for co, first, second in cases:
        for record in (first, second):
            record["duration"] = shared.get(record["id"]) == co
    model = {k: r["blend"] for k, r in stats["models"].items()}
    payload = json.dumps(
        [cases, model, stats["models"][1]], ensure_ascii=False, separators=(",", ":")
    )
    page = Path("template.html").read_text()
    assert page.count("/*DATA*/") == 1
    out = Path("docs")
    out.mkdir(exist_ok=True)
    page = page.replace("</main>", extension() + "</main>")
    (out / "index.html").write_text(
        page.replace("/*DATA*/", payload.replace("<", r"\u003c"))
    )


if __name__ == "__main__":
    build()
