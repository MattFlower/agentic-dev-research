"""Check existing CI patches when an unrelated check is already registered. No inference."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from confirm_handoff import BENCH, base, collect, decode, proposals


def registration(source):
    anchor = 'transient === "missing" ? [] :'
    replacement = ('transient === "missing" ? [{ ...pr.check, id: 991, name: "another", '
                   'head_sha: sha, status: "completed", conclusion: "success" }] :')
    if source.count(anchor) != 1:
        raise ValueError("Unexpected test version")
    return source.replace(anchor, replacement)


def replay(dev, context, previous, scope, folder):
    with TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        shutil.copytree(context / "main/ci", work / "ci", symlinks=True)
        fixture = work / "ci/test/private.test.ts"
        if fixture.resolve() != fixture:
            raise ValueError("Unexpected symlink")
        fixture.write_text(registration(fixture.read_text()))
        controls = BENCH.calibration(work, True, ["ci"])
        results = {}
        for evidence in (False, True):
            jobs, _ = proposals(dev, context, previous, scope, evidence)
            group = {k: job for k, job in jobs.items() if k[0] == "ci"}
            for key, saved in collect(folder, group, False).items():
                label = "-".join(key)
                source = base.apply_edits(jobs[key]["source"], decode(saved["reply"]["result"])["edits"])
                BENCH.run(work, "ci", source, label)
                results[label] = BENCH.read(work, "ci", source, label)
        if len(results) != 17:
            raise ValueError("Changed inventory")
        return dict(controls=controls, results=results)


if __name__ == "__main__":
    print(json.dumps(replay(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))
