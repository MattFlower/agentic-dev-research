"""Audit saved Ask first explanations. Optional source check uses dev Git objects only."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess

from tier_conflicts import load, reason, reports


def normalize(text):
    marks = {"//", "///", "//!", "/*", "/**", "*/", "*", "#", ">"}
    return " ".join(word for word in text.split() if word not in marks)


def matches(quote, text):
    quote = quote.strip().strip("\"'`“”‘’«»").strip()
    pieces = [s.strip() for s in normalize(quote).replace("…", "...").split("...")
              if len(s.strip()) >= 12]
    source = normalize(text)
    return bool(pieces) and all(piece in source for piece in pieces)


@lru_cache(maxsize=512)
def source(repo, sha, path):
    if not re.fullmatch("[a-f0-9]{40}", sha) or not re.fullmatch(r"[\w./-]+", path):
        raise ValueError("Unexpected revision or source path")
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])
    if not git("ls-tree", "-z", sha, "--", path):
        return ""
    return git("cat-file", "blob", f"{sha}:{path}").decode()


def audit(cases=None, repo=None):
    counts, targets, origins = Counter(), Counter(), Counter()
    paths, head_cases = Counter(), set()
    for _, case, findings in reports():
        tiers = {f["id"]: f["tier"] for f in findings}
        for f in findings:
            if f["tier"] != "ask":
                continue
            counts["ask"] += 1
            c = f.get("check", {})
            if c.get("harmWhy"):
                counts["harm_explanations"] += 1
                refs = set(re.findall(r"\bF[0-9]+\b", c["harmWhy"]))
                if refs:
                    counts["mentions_id"] += 1
                    destinations = sorted({tiers.get(i, "missing") for i in refs})
                    targets[c["harm"] + " to " + ",".join(destinations)] += 1
            kind = reason(f)
            if kind not in ("reading", "stated_intent"):
                continue
            counts[kind] += 1
            if not c["passageFound" if kind == "reading" else "quoteFound"]:
                counts[kind + "_unverified"] += 1
            elif kind == "stated_intent":
                if c["source"].lower().startswith("request"):
                    counts["request_verified"] += 1
                elif cases is not None:
                    path = c["source"].split()[0].split(":")[0]
                    hits = [rev for rev in ("base", "head")
                            if matches(c["quote"], source(repo, cases[case][rev], path))]
                    origins["+".join(hits) or "neither"] += 1
                    if hits == ["head"]:
                        paths[path.split("/")[0]] += 1
                        head_cases.add(case)
    result = dict(counts=dict(counts), targets=dict(targets))
    if cases is not None:
        result.update(file_quotes=dict(origins), head_only_paths=dict(paths),
                      head_only_cases=len(head_cases))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev", type=Path)
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    if bool(args.dev) != bool(args.repo):
        parser.error("Supply --dev and --repo together")
    dev = None
    if args.dev:
        dev = {c["id"]: c for c in load(args.dev)["cases"] if c["split"] == "dev"}
    print(json.dumps(audit(dev, args.repo), indent=2))
