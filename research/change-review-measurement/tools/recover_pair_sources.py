"""Supplementary dev replay using the exact recorded Git tree, never a live file."""
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


def recovered_root(repo, case, root, scratch, missing, prefixes):
    """Rebuild just missing regular blobs in a new scratch directory.

    review_eval excludes the top-level evals folder. Match the resulting tree
    to the actual saved reviewedTree before reading any file data. All Git
    writes go into a disposable, empty repository.
    """
    cid = case["id"]
    if (case["split"] != "dev" or not re.fullmatch("review-[0-9]{3}", cid)
            or not re.fullmatch("[0-9a-f]{40}", case["head"]) or not missing):
        raise ValueError("Invalid recovery case")
    report_path = Path("reports") / (cid + ".1.json")
    cap_path = Path("captures") / (cid + ".1.json")
    report = json.loads((root / report_path).read_text())
    cap = json.loads((root / cap_path).read_text())
    if (not re.fullmatch("cr-[0-9a-z-]+", report["id"]) or report["request"] != case["input"]["prompt"]
            or cap["reportId"] != report["id"] or cap["caseId"] != cid or cap["split"] != "dev"):
        raise ValueError("Mismatched development case")
    snap_path = Path("data/change-reviews") / (report["id"] + ".snapshot.json")
    snap = json.loads((root / snap_path).read_text())
    if snap["reviewId"] != report["id"] or any(snap[k] != report[k] for k in ("base", "head")):
        raise ValueError("Mismatched snapshot")
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], stderr=subprocess.DEVNULL)
    top = git("ls-tree", "-z", case["head"]).split(b"\0")
    tree = b"".join(e + b"\0" for e in top if e and e.partition(b"\t")[2] != b"evals")
    with TemporaryDirectory(dir=scratch) as tmp:
        subprocess.run(["git", "init", "--bare", "-q", tmp], check=True)
        actual = subprocess.check_output(["git", "-C", tmp, "mktree", "--missing", "-z"], input=tree)
    if actual.decode().strip() != report["reviewedTree"]:
        raise ValueError("Could not reproduce reviewed tree")
    size = sum(len(r["content"].encode()) for r in snap["files"].values())
    for name in sorted(missing):
        if (not name.startswith(prefixes) or name in snap["files"]
                or any(part in ("", ".", "..", ".git") for part in name.split("/"))):
            raise ValueError("Invalid missing path")
        entry = git("ls-tree", "-z", case["head"], "--", ":(literal)" + name)
        if not re.fullmatch(rb"100(644|755) blob [0-9a-f]{40}\t" + re.escape(name.encode()) + b"\x00", entry):
            raise ValueError("Expected one regular file")
        oid = entry.partition(b"\t")[0].split()[2].decode()
        length = int(git("cat-file", "-s", oid))
        size += length
        if not 0 < length <= 512 * 1024 or size > 4 * 1024 * 1024:
            raise ValueError("Snapshot budget exceeded")
        data = git("cat-file", "blob", oid)
        if b"\x00" in data or len(data) != length:
            raise ValueError("Unexpected source content")
        snap["files"][name] = dict(content=data.decode("utf-8"), truncated=False)
    dest = scratch / "supplement"
    for path in (report_path, cap_path, snap_path):
        (dest / path).parent.mkdir(mode=0o700, parents=True)
        with (dest / path).open("xb") as out:
            out.write(json.dumps(snap).encode() if path == snap_path else (root / path).read_bytes())
    return dest
