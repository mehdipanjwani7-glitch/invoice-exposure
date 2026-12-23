"""Recompute from the frozen source using SQLite, independently of the analysis code."""

import csv
import json
import sqlite3
from decimal import Decimal
from pathlib import Path


def require(ok, description):
    if not ok:
        raise ValueError(description)


def verify():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute(
        "create table raw(id text,co text,name text,reg text,s text,e text,filed text,contracts text,paid text,d integer,a integer,b integer,c integer,x integer,y integer,z integer)"
    )
    with open("data/reports.jsonl", encoding="utf8") as f:
        db.executemany(
            "insert into raw values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (json.loads(line) for line in f),
        )
    db.executescript("""
    create table eligible as
    with keyed as (select *,count(*) over(partition by co,s,e) as windows from raw)
    select *,31*max(b-1,0)+61*max(c-1,0) as num, a+b+c+3 as den from keyed
    where reg in ('Regime-2','Regime-3') and contracts='True' and paid='True'
    and s>='2025-01-01' and julianday(e)-julianday(s) between 149 and 209
    and e<=filed and filed<='2026-12-23' and windows=1
    and min(d,a,b,c,x,y,z)>=0 and x+y+z=100 and a+b+c>=1000000
    and (x=0 or a>0) and (y=0 or b>0) and (z=0 or c>0)
    and 31*max(y+z-1,0)+30*max(z-1,0)<=100*(1+d);
    create table tested as
    select *, num-den*(d+1) as gap, num>=den*(11+d) as ten,
    num*20>=den*(281+20*d) as robust, d<=30 and num>45*den as flip,
    case when c>1 and a+b>2 and z<99 then 100*(c-1)*(99-z)/((a+b+2)*(z+1)) end as ratio,
    lead(id) over w as next_id, lead(s) over w as next_start,
    row_number() over(partition by co order by e desc,s desc,id desc) as rank
    from eligible window w as (partition by co order by e,s,id);
    """)
    rows = {r["id"]: r for r in db.execute("select * from tested")}
    with open("../docs/pound-days/evidence.csv", newline="") as f:
        seen = set()
        for v in csv.DictReader(f):
            i = v["id"]
            r = rows[i]
            require(i not in seen, i)
            seen.add(i)
            for k, col in zip(
                [
                    "company",
                    "start",
                    "end",
                    "filed",
                    "regime",
                    "days",
                    "early",
                    "middle",
                    "tail",
                    "p30",
                    "p60",
                    "p61",
                ],
                ["co", "s", "e", "filed", "reg", "d", "a", "b", "c", "x", "y", "z"],
            ):
                require(v[k] == str(r[col]), (i, k))
            for k in ("ten", "robust", "flip"):
                require(str(bool(r[k])) == v[k], (i, k))
            for k, num in [("floor_days", r["num"]), ("gap_days", r["gap"])]:
                require(100 * Decimal(v[k]) == num * 100 // r["den"], (i, k))
            require(
                (100 * Decimal(v["size_floor"]) if v["size_floor"] else None)
                == r["ratio"],
                (i, "size"),
            )
        require(seen == set(rows), "Eligible populations differ")
    results = json.loads(Path("results.json").read_text())
    for key, where in [
        ("all", "1"),
        ("latest", "rank=1"),
        ("over_10m", "den>=10000003"),
        ("all_bands_positive", "min(x,y,z)>0"),
        ("early", "e<'2026-01-01'"),
        ("later", "e>='2026-01-01'"),
    ]:
        actual = db.execute(
            """select count(*) n,sum(gap>0) above,sum(ten) ten,count(distinct case when ten then co end) issuers_ten,
        sum(case when ten and ratio>=1000 then 1 else 0 end) ten_with_size_10,sum(flip) flip,sum(robust) survive_5pct from tested where """
            + where
        ).fetchone()
        require(dict(actual) == (results.get(key) or results["sensitivity"][key]), key)
    for k, total in results["thresholds"].items():
        require(
            total
            == db.execute("select sum(gap>=den*?) from tested", (int(k),)).fetchone()[
                0
            ],
            k,
        )
    pairs = {
        (r["id"], r["next_id"])
        for r in db.execute("select * from tested where date(e,'+1 day')=next_start")
    }
    with open("../docs/pound-days/pairs.csv") as f:
        links = list(csv.DictReader(f))
    require(
        len(pairs) == len(links) == results["pairs"]
        and pairs == {(p["first"], p["second"]) for p in links},
        "Pairs",
    )
    both = [(a, b) for a, b in pairs if rows[a]["ten"] and rows[b]["ten"]]
    require(
        len(both) == results["both_ten"]
        and len({rows[a]["co"] for a, b in both}) == results["repeat_companies"]
        and sum(rows[a]["ten"] for a, b in pairs) == results["first_ten"],
        "Repeats",
    )
    return len(rows), len(pairs)


if __name__ == "__main__":
    print("Verified reports and adjacent pairs", verify())
