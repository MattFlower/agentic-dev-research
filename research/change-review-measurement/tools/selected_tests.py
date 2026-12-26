"""Rank literal TypeScript tests from an isolated dev revision without executing them."""
from collections import Counter
import json
from math import log
from pathlib import Path
import posixpath
import re
import subprocess

HERE = Path(__file__).resolve().parent
SIZE = 8


def words(value):
    value = re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
    return {t.removesuffix("s") if len(t) > 4 else t for t in re.findall("[a-z0-9]+", value.lower())
            if len(t) >= 3 and t not in {"and", "the", "for", "with", "this", "from", "that", "are",
                                      "they", "its", "has", "when", "not", "but", "can", "was", "then"}}


def parse(root, deps, *, families=False):
    files = {p.relative_to(root).as_posix(): p.read_text() for p in sorted((root / "test").rglob("*.test.ts"))
             if p.resolve() == p and "evals" not in p.parts and "holdout" not in p.name}
    command = ["node", HERE / "selected_tests.mjs", deps] + (["--families"] if families else [])
    raw = subprocess.check_output(command, input=json.dumps(files).encode(),
                                  timeout=90)
    return json.loads(raw)


def features(rows):
    prepared, df = [], Counter()
    for row in rows:
        name = row["title"]
        if not 12 <= len(name) <= 180 or not name.isprintable() or re.search(r"held.?out|holdout", name, re.I):
            continue
        title = words(name)
        body = words(row["body"])
        section = words(" ".join(row["groups"]))
        imports = {posixpath.normpath(posixpath.join(posixpath.dirname(row["path"]), i))
                   for i in row["imports"] if i.startswith(".")}
        prepared.append((row, title, body, section, imports))
        df.update(body | section)
    return prepared, {t: log((len(prepared) + 1)/(n + 1)) for t, n in df.items()}


def rank(corpus, target, leads, changed):
    # Use only checked lead data. No secondary accounts, hidden assertions or previous results.
    prepared, weights = corpus
    query = words(" ".join(f["title"] + " " + f["failureScenario"] for f in leads))
    def score(terms):
        return sum(weights[t] for t in sorted(query & terms))
    ranked = []
    for row, title, body, section, imports in prepared:
        path = row["path"]
        overlap = score(body)
        value = (2 * score(title) + score(section) + overlap / (1 + len(body)/100)
                 + 10 * (target in imports) + 3 * (path in changed))
        ranked.append((round(value, 6), row))
    return sorted(ranked, key=lambda item: (-item[0], item[1]["path"], item[1]["title"]))


def select(ranked, size=SIZE):
    chosen, seen, counts = [], set(), Counter()
    for score, row in ranked:
        name, path = row["title"], row["path"]
        if score <= 0 or name in seen or counts[path] >= 3:
            continue
        chosen.append(row)
        counts[path] += 1
        seen.add(name)
        if len(chosen) == size:
            break
    return chosen


def placebo(ranked, chosen):
    # Match character length with low-ranked names from other modules.
    excluded = {r["path"] for r in chosen}
    pool = [r for _, r in ranked[len(ranked)*3//4:] if r["path"] not in excluded]
    result = []
    used = {r["title"] for r in chosen}
    for item in chosen:
        name = min((r["title"] for r in pool if r["title"] not in used),
                   key=lambda t: (abs(len(t)-len(item["title"])), t))
        used.add(name)
        result.append(name)
    return result
