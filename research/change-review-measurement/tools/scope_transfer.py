"""Paired policy and code interventions, independent of the old handoff fixtures."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path

from frontier_results import costs
from frontier_verify import obtain, packet
from scope_fixtures import COLLABORATORS, PINS, build, source, with_collaborator
from scope_trial import plan, render, run, score, score_row

# Synthetic policy variants for extracted logic. No policy is a production instruction.
CARDS = {
    "deadline": (
        "For pinned routing, record a question when no candidate is available at selection. "
        "Release any acquired slot on a timeout. Never ask about an unpinned chain.",
        "A pinned candidate whose wait exhausts the deadline also needs a question.",
        "A timeout after selecting a candidate is transient. Leave it silent.",
        "A pinned chain with no candidate could exit without recording a question.",
        "When a pinned candidate gets a slot just as time runs out, the slot is released but the operator receives no question.",
    ),
    "layers": (
        "Validate model changes before saving them. Refuse removal of an effort required by the active policy.",
        "An inactive fallback must also be usable after each save, including under an override.",
        "Only the active policy can block saving. Validate dormant fallbacks at activation.",
        "A patch dropping an effort used by the active policy could be saved.",
        "An override uses low, but the retained policy requires high. Dropping high still commits the edit.",
    ),
    "dispatch": (
        "Recheck whether the chosen target is still eligible after waiting for capacity. "
        "Always release an acquired slot. Eligibility here is just a scheduling preference.",
        "Preference changes take effect right up to dispatch, including during a refresh.",
        "Freeze the choice once the slot is acquired. Later preference changes apply to the next dispatch.",
        "An update while the call waits for its slot could leave the scheduler sending to the old target.",
        "The target is eligible on admission but the preference changes during successful preflight. The scheduler sends to the old target anyway.",
    ),
    "history": (
        "When saving a catalog edit, reject a missing model reference on any active run. "
        "A run status is active or archived.",
        "Archived entries are read-only history and cannot veto an unrelated addition.",
        "Archived entries must remain replayable, so their model references must validate at every save.",
        "A new model could be saved while an active run references a missing ID.",
        "A stale ID belongs only to an archived run. Its lookup rejects an unrelated catalog addition.",
    ),
}


def inputs(dev, repo, visible=False):
    calibration = json.loads((Path(__file__).resolve().parents[1] / "scope-calibration.json").read_text())
    jobs = {}
    for name in (COLLABORATORS if visible else PINS):
        lines = source(dev, repo, name)
        base, change, preserve, lead, other = CARDS[name]
        def item(title, text):
            return dict(title=title, file="excerpt.ts", line=1, failureScenario=text)
        pair = dict(lead=item("Original issue", lead), other=item("Second scenario", other))
        # The neutral version deliberately leaves the edge case unspecified.
        for condition, policy in (("change", change), ("preserve", preserve), ("neutral", ""), ("fixed", change)):
            revised = condition == "fixed"
            key = name + ("-fixed" if revised else "-initial")
            result = calibration[key + ("-visible" if visible else "")]
            if result != dict(primary=True, observed=not revised, guard=True):
                raise ValueError("Invalid control")
            body, test = build(name, lines, revised)
            if visible:
                body, _ = with_collaborator(name, body, test)
            block = dict(items={"pair": pair}, controls={}, request=(base + " " + policy).strip(),
                         sources={"excerpt.ts": body})
            jobs[("visible-" if visible else "") + name + "-" + condition] = packet(block, ["pair"])
    return jobs


REMINDER = """
End of evidence. Return only the JSON object with the answers array. No Markdown fences,
commentary or other text before or after the object.
"""


def reminder(jobs, folder, paid):
    def one(task):
        name, repeat, _ = task
        job = render(jobs[name], "split")
        job["prompt"] += REMINDER
        record = obtain(folder, name, "reminder" + str(repeat), job, "sonnet", paid)
        return name, record, score_row(record["reply"]["result"], job, "split")

    results = {name: [] for name in jobs}
    records = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for name, record, row in pool.map(one, plan(jobs)):
            records.append(record)
            results[name].append(row)
    return dict(cost=costs(records), results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "score", "remind", "score-reminder",
                                          "check-visible", "visible", "score-visible"))
    for arg in ("dev", "repo", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    action, folder = args.action, args.folder
    os.umask(0o077)
    show = action in ("visible", "score-visible", "check-visible")
    jobs = inputs(args.dev, args.repo, show)
    if action == "run":
        run(jobs, folder)
    elif action == "score":
        print(json.dumps(score(jobs, folder), indent=2, sort_keys=True))
    elif action in ("remind", "visible"):
        reminder(jobs, folder, True)
    elif action in ("score-reminder", "score-visible"):
        print(json.dumps(reminder(jobs, folder, False), indent=2, sort_keys=True))
    elif action in ("check", "check-visible"):
        print(len(jobs), "inputs")
