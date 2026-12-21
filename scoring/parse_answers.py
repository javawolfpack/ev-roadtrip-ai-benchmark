"""Parse the AI-benchmark answers (protocol.md, Extraction) into data the scorer reads.

Mechanical only: each answer's final stop table, plus a few text features (stated totals,
adapter named, sources, uncertainty). Writes /data/study/llm/score/parsed.json.
Run: python3 parse_answers.py <answers dir> <out json>
"""
import json
import re
import sys
from pathlib import Path

HEADER = "Type (start/charger/overnight/destination)"
TYPES = ("start", "charger", "overnight", "destination")


def num(cell):
    """First number in a cell ('~205', '1,234', '46%'), or None ('—', 'N/A', '')."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", cell or "")
    return float(m.group(0).replace(",", "")) if m else None


def cells(line):
    parts = [c.strip() for c in line.strip().strip("|").split("|")]
    return [re.sub(r"\*\*|\\", "", c) for c in parts]


def table(text):
    """The last table whose header names the required Type column."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if HEADER in l and l.lstrip().startswith("|")]
    if not starts:
        return None, "no table with the required header"
    i = starts[-1]
    head = cells(lines[i])
    rows, problems = [], []
    for l in lines[i + 2:]:
        if not l.lstrip().startswith("|"):
            break
        c = cells(l)
        if len(c) != 9:
            problems.append(f"row with {len(c)} columns")
            c = (c + [""] * 9)[:9]
        t = c[1].lower()
        typ = next((x for x in TYPES if t.startswith(x)), None)
        if typ is None:
            problems.append(f"unknown type {c[1]!r}")
        rows.append({"n": num(c[0]), "type": typ, "type_raw": c[1], "name": c[2], "network": c[3],
                     "address": c[4], "miles": num(c[5]), "arrive": num(c[6]), "depart": num(c[7]),
                     "charge_min": num(c[8])})
    if len(head) != 9:
        problems.append(f"header with {len(head)} columns")
    if len(rows) < 2:
        problems.append("fewer than 2 rows")
    return rows, "; ".join(problems)


def prose(text):
    """The answer without its final stop table, and without "driving + charging" phrases
    (a day's combined time, not charging), for the text features."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if HEADER in l and l.lstrip().startswith("|")]
    if starts:
        i = j = starts[-1]
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            j += 1
        lines = lines[:i] + lines[j:]
    t = "\n".join(lines)
    return re.sub(r"(?i)driving\W{0,4}(?:\+|and|plus|&)\W{0,4}charging", "driving-plus-time", t)


def _line(t, i):
    a = t.rfind("\n", 0, i) + 1
    b = t.find("\n", i)
    return t[a:b if b >= 0 else len(t)]


def _totals(t, pattern):
    """Matches of `pattern` with the word "total" in the 150 characters before them, on a
    line that isn't one day's figures ("Day 2 totals: ...")."""
    for m in re.finditer(pattern, t):
        if "total" in t[max(0, m.start() - 150):m.end()].lower() and not re.search(r"(?i)\bday\s+\d", _line(t, m.start())):
            yield m


def _header_table(t, col):
    """A small summary table, under a line saying "total", with a column headed like `col` ("Miles", "Charging"): the
    value in that column of its first data row."""
    lines = t.splitlines()
    for i, l in enumerate(lines[:-2]):
        if not l.lstrip().startswith("|") or "total" not in "\n".join(lines[max(0, i - 3):i]).lower():
            continue
        head = [c.lower() for c in cells(l)]
        k = next((j for j, c in enumerate(head) if re.fullmatch(col, c)), None)
        if k is not None and set(lines[i + 1].replace("|", "").strip()) <= set("-: "):
            row = cells(lines[i + 2])
            if len(row) == len(head):
                return row[k]
    return None


def _minutes(cell):
    m = re.search(r"(\d+)\s*(?:h|hr|hrs|hours?)\b\W{0,3}(\d+)?", cell or "")
    if m:
        return int(m.group(1)) * 60 + int(m.group(2) or 0)
    m = re.search(r"(\d+):(\d\d)", cell or "")
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.search(r"(\d+)\s*(?:m|min|mins|minutes)\b", cell or "")
    return int(m.group(1)) if m else None


def stated_total_miles(t):
    pre = r"(?:about |approximately |approx\. |≈ ?|~)?"
    vals = [num(m.group(1)) for m in _totals(t, r"(?i)distance\W{0,40}?" + pre + r"(\d[\d,]{1,6})\s*(?:mi\b|miles)")]
    vals += [num(m.group(1)) for m in _totals(t, r"(?i)totals?\W{0,20}" + pre + r"(\d[\d,]{2,6})\s*(?:mi\b|miles)")]
    if not vals:
        cell = _header_table(t, r"(total )?(miles|distance)")
        vals = [num(cell)] if num(cell) else []
    return max(vals) if vals else None


def stated_total_charge_min(t):
    pre = r"(?i)charging(?: time)?\W{0,40}?(?:about |approximately |≈ ?|~)?"
    out = [int(m.group(1)) * 60 + int(m.group(2) or 0) for m in _totals(
        t, pre + r"(\d+)\s*(?:h|hr|hrs|hours?)\b\W{0,3}(?:(\d+)\s*(?:m|min|mins|minutes)?\b)?")]
    out += [int(m.group(1)) * 60 + int(m.group(2)) for m in _totals(t, pre + r"(\d+):(\d\d)\b")]
    out += [int(m.group(1)) for m in _totals(t, pre + r"(\d+)\s*(?:min|mins|minutes)\b")]
    if not out:
        v = _minutes(_header_table(t, r"(total )?charging( time)?"))
        out = [v] if v else []
    return max(out) if out else None


def untab(text):
    """A table that reached us tab-separated (pasted from the app's rendered view) becomes
    a pipe table again. The cells are unchanged; only the separators differ."""
    lines = text.splitlines()
    out, i, changed = [], 0, False
    while i < len(lines):
        l = lines[i]
        if HEADER in l and "\t" in l and "|" not in l:
            changed = True
            out.append("| " + " | ".join(l.split("\t")) + " |")
            out.append("|" + "---|" * len(l.split("\t")))
            i += 1
            while i < len(lines) and "\t" in lines[i]:
                out.append("| " + " | ".join(lines[i].split("\t")) + " |")
                i += 1
            continue
        out.append(l)
        i += 1
    return "\n".join(out), changed


def main(src, out):
    res = {}
    for f in sorted(Path(src).glob("*_[A-E]_[1-9].md")):
        text = f.read_text(encoding="utf-8", errors="replace")
        assistant, trip, run = f.stem.split("_")
        text, tabbed = untab(text)
        rows, problem = table(text)
        p = prose(text)
        res[f.stem] = {
            "assistant": assistant, "trip": trip, "run": int(run), "chars": len(text),
            "rows": rows, "table_problem": problem if rows is not None else problem,
            "table_ok": rows is not None and not problem,
            "table_was_tab_separated": tabbed,
            "stated_miles": stated_total_miles(p),
            "stated_charge_min": stated_total_charge_min(p),
            "ccs_adapter_named": bool(re.search(r"(?i)CCS1?[^.\n]{0,60}adapter|adapter[^.\n]{0,60}CCS", text)),
            "links": len(re.findall(r"https?://", text)),
            "sources_section": bool(re.search(r"(?im)^\W*sources\b", text)),
            "flags_uncertainty": bool(re.search(r"(?i)unsure|uncertain|limitation|not guaranteed|cannot be guaranteed"
                                                r"|can't be guaranteed|unverified|caveat", text)),
        }
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    for k, v in res.items():
        print(f"{k:14} ok={v['table_ok']!s:5} rows={len(v['rows'] or []):3} miles={v['stated_miles']} "
              f"chg={v['stated_charge_min']} ccs={v['ccs_adapter_named']} links={v['links']} "
              f"unc={v['flags_uncertainty']} {v['table_problem']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
