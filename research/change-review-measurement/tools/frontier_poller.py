"""Check whether a mergeability nudge and stale access advice require separate tests."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from fix_outcomes import listings, run_tests
from frontier_verify import jobset


def variants(source):
    anchor = "      } else return null;\n    }\n    if (!nudge) return undefined;"
    if source.count(anchor) != 1:
        raise ValueError("Changed poller")
    for name, condition in [("original", " else return null;"), ("nudge", " else if (!nudge) return null;"),
                            ("always_continue", ""), ("when_ready", " else if (!ready()) return null;")]:
        yield name, source.replace(anchor, anchor.replace(" else return null;", condition))


def measure(dev, context, folder):
    path = "src/integrations/github-poller.ts"
    block = jobset(dev, context)["review-053"]
    source = block["sources"][path]
    if {v["file"] for v in block["items"]["review-053/F4"].values()} != {path}:
        raise ValueError("Not the paired finding")
    with TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        scratch = root / "ci"
        shutil.copytree(context / "main/ci", scratch, symlinks=True)
        if (scratch / path).read_text() != source or (scratch / path).resolve() != scratch / path:
            raise ValueError("Wrong source")
        tests = (scratch / "test/ci-classifier.test.ts").read_text()
        fixture = scratch / "test/private.test.ts"
        if fixture.resolve() != fixture:
            raise ValueError("Unexpected symlink")
        fixture.write_text(tests[:tests.index('test("')] + Path(__file__).with_suffix(".ts").read_text())
        result = {}
        for name, variant in variants(source):
            outcome = run_tests(root, "ci", variant, "ci-" + name, target=path, suite="ci-classifier",
                                contract=(61, {"nudge"}, {"fresh"}, "stale"))
            log = (root / ("ci-" + name + ".testlog")).read_text()
            failed = [n for status, n in listings(log) if status == "fail" and not n.startswith("hidden ")]
            result[name] = dict(nudge=outcome["primary"], clears_stale=outcome["secondary"] == "pass",
                                preserves_new=outcome["guards"], regressions=len(failed),
                                access_regression=any("CI detail access failures" in n for n in failed))
        return result


if __name__ == "__main__":
    print(json.dumps(measure(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
