"""Measure repeated PR reads on an unchanged poll, using a one-poll response stub."""
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from fix_outcomes import run_tests
from frontier_verify import jobset


def variants(source):
    entry = "const read = async (path: string) => {"
    if source.count(entry) != 1:
        raise ValueError("Missing read boundary")
    yield "original", source
    for label, condition in (("list", 'path.startsWith("commits/")'),
                             ("detail", '!path.startsWith("commits/")'), ("both", "true")):
        stub = """
    const canned = (globalThis as any).__repeatResponses;
    const endpoint = root + "/" + path;
    if (canned?.has(endpoint) && (CONDITION)) return canned.get(endpoint);
""".replace("CONDITION", condition)
        yield label, source.replace(entry, entry + stub)


def measure(dev, context, folder):
    block = jobset(dev, context)["review-053"]
    path = "src/integrations/ci-classifier.ts"
    pair = block["items"]["review-053/F17"]
    if pair["other"]["file"] != path:
        raise ValueError("Wrong partner")
    with TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        scratch = root / "ci"
        shutil.copytree(context / "main/ci", scratch, symlinks=True)
        for file in (path, pair["lead"]["file"]):
            if (scratch/file).read_text() != block["sources"][file]:
                raise ValueError("Wrong archived source")
        tests = (scratch / "test/ci-classifier.test.ts").read_text()
        fixture = scratch / "test/private.test.ts"
        if fixture.resolve() != fixture:
            raise ValueError("Unexpected symlink")
        fixture.write_text(tests[:tests.index('test("')] + Path(__file__).with_suffix(".ts").read_text())
        results = {}
        for name, variant in variants(block["sources"][path]):
            outcome = run_tests(root, "ci", variant, "ci-" + name, target=path, suite="ci-classifier",
                                contract=(61, {"list"}, {"recovery"}, "detail"))
            log = (root / ("ci-" + name + ".testlog")).read_text()
            samples = re.findall(r"^SAMPLE=(.*)$", log, re.M)
            if len(samples) != 1:
                raise ValueError("Missing sample: " + str([line[:100] for line in log.splitlines()
                                                          if "error:" in line or "Received:" in line][:6]))
            sample = json.loads(samples[0])
            if outcome["regressions"] or not outcome["guards"] or not sample["oneNotice"] or not sample["recovered"]:
                raise ValueError(f"Check guards for {name}: {outcome}, {sample}")
            counts = sample["repeat"]
            if (outcome["primary"] != (counts[0] == 0)
                    or (outcome["secondary"] == "pass") != (counts[1:] == [0, 0, 0])):
                raise ValueError("Inconsistent repeated tests")
            results[name] = dict(**sample, **outcome)
    return results


if __name__ == "__main__":
    print(json.dumps(measure(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
