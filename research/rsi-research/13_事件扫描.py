#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSI-Research 事件扫描器（arXiv）
用法:
  python 13_事件扫描.py         # 扫三条查询, 新条目追加 14_事件台账.csv
  python 13_事件扫描.py --dry   # 只看不写
输出:
  新条目分级 T1 高 / T2 中 / T3 低；出现 T1 打印 TRIGGER=YES（按 12_规则_更新机制.md §1 T1 流程处理）
"""
import csv
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
LEDGER = BASE / "14_事件台账.csv"
FIELDS = ["date", "arxiv_id", "title", "tier", "trigger", "note"]

QUERIES = [
    'abs:"recursive self-improvement"',
    'abs:"self-improving agent"',
    'abs:"self-improvement loop"',
]
T1_PAT = re.compile(r"swap test|same[- ]start|matched budget|cross[- ]generation|fixed compute|multi[- ]generation", re.I)
T2_PAT = re.compile(r"recursive self-improvement|self-improv|closed loop|harness", re.I)


def fetch(q, max_results=20):
    url = ("https://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(q)
           + f"&sortBy=submittedDate&sortOrder=descending&max_results={max_results}")
    req = urllib.request.Request(url, headers={"User-Agent": "RSI-Research/1.0 (research)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "ignore")


def parse(xml):
    out = []
    for m in re.finditer(r"<entry>(.*?)</entry>", xml, re.S):
        e = m.group(1)
        aid = re.search(r"<id>http://arxiv\.org/abs/([^<]+)</id>", e)
        title = re.search(r"<title>(.*?)</title>", e, re.S)
        pub = re.search(r"<published>([^<]+)</published>", e)
        summ = re.search(r"<summary>(.*?)</summary>", e, re.S)
        if not (aid and title):
            continue
        out.append({
            "arxiv_id": aid.group(1).strip(),
            "title": " ".join(title.group(1).split()),
            "published": pub.group(1) if pub else "",
            "summary": " ".join((summ.group(1) if summ else "").split())[:400],
        })
    return out


def tier_of(entry):
    text = entry["title"] + " " + entry["summary"]
    if T1_PAT.search(text):
        return "T1", "YES"
    if T2_PAT.search(text):
        return "T2", "no"
    return "T3", "no"


def load_seen():
    if not LEDGER.exists():
        return set(), set()
    seen, seen_title = set(), set()
    with open(LEDGER, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            seen.add(row.get("arxiv_id", ""))
            seen_title.add(row.get("title", "").strip().lower())
    return seen, seen_title


def main():
    dry = "--dry" in sys.argv
    seen, seen_title = load_seen()
    new_rows = []
    scan_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for q in QUERIES:
        try:
            xml = fetch(q)
        except Exception as ex:
            print(f"[WARN] query failed: {q} -> {type(ex).__name__}: {ex}")
            continue
        for e in parse(xml):
            if e["arxiv_id"] in seen:
                continue
            if e["title"].strip().lower() in seen_title:
                continue
            t, trig = tier_of(e)
            note = e["summary"][:120].replace("\n", " ")
            new_rows.append({
                "date": e["published"][:10] or scan_date,
                "arxiv_id": e["arxiv_id"],
                "title": e["title"][:180],
                "tier": t,
                "trigger": trig,
                "note": note,
            })
            seen.add(e["arxiv_id"])
            seen_title.add(e["title"].strip().lower())

    if not new_rows:
        print("TRIGGER=NO  (no new entries)")
        return

    any_t1 = any(r["trigger"] == "YES" for r in new_rows)
    print(f"new entries: {len(new_rows)}  T1={sum(1 for r in new_rows if r['tier']=='T1')} "
          f"T2={sum(1 for r in new_rows if r['tier']=='T2')} T3={sum(1 for r in new_rows if r['tier']=='T3')}")
    for r in new_rows[:30]:
        mark = "  <<< TRIGGER" if r["trigger"] == "YES" else ""
        print(f"  [{r['tier']}] {r['date']} {r['arxiv_id']}  {r['title'][:90]}{mark}")

    if dry:
        print("dry-run: not written")
        return

    exists = LEDGER.exists()
    with open(LEDGER, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists:
            w.writeheader()
        w.writerows(new_rows)
    print(f"appended -> {LEDGER.name}")
    print("TRIGGER=YES" if any_t1 else "TRIGGER=NO")


if __name__ == "__main__":
    main()
