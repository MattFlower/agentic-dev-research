"""Produce an experimental prompt variant on stdout for Tempest or Accelerate."""
from argparse import ArgumentParser
from pathlib import Path

ASSERTION = "Each finding below has already been checked: the code does what it says, and this change caused it. "
CAUSE = """Compare the described entry point, recipient, guard and effect at base and head for the same input. In why, cite the base route and head route or explain which route is absent. An equivalent interface under a new name is the same path. An old helper, storage location or exposure through a different channel alone does not establish before. A new output that reaches an unchanged weakness is new_path, even if some other output already exposed the value. Reserve change for a faulty edit or an explicit unmet requirement. If the route cannot be traced, answer unsure to holds."""
INTENT = """Check that the quoted decision covers the precise effect on this recipient. A documented limitation of a shared helper alone does not establish that a new caller is meant to expose the result. Respect an explicit decision covering the caller or all consumers."""
SCOPE = """Identify the smallest behaviour change that would fix the claim and the contract or code invariant it would restore. Look for a defensible interpretation under which the current behaviour is correct. Require the quoted passage below for that interpretation. A contradiction in the program's own logic needs no written requirement. Do not propose a patch."""
RECOVERY = """These are candidate recovery failures. Verify the recovery guarantee in the request, documentation, test or recovery code. Trace one reachable interrupted or persisted state through the next supported operation. Cite the guarantee, state and first failing operation in why. An impossible checkpoint or working retry fails the claim. If the guarantee or path is unsupported, answer unsure to holds. This is a diagnostic only."""


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected exactly one {old!r} in the baseline")
    return source.replace(old, new)


def variant(source, arm):
    if arm == "ranked":
        # For replay.rs only. Recover even those sent to harm by the reading
        # question. This sample had an explanation for every ranked entry.
        return replace_once(source, "decide::would_be_weighed(finding, &before_questions(check))",
                            "(!check.harm_why.trim().is_empty())")
    if arm == "standalone":
        marker = "For each finding read the code it names and answer two things"
        instruction = ("Write each explanation so it stands on its own. Describe the concrete "
                       "harm and how it occurs, even if another item overlaps. Never cite or "
                       "compare another finding or mention finding IDs in the explanation. "
                       "Use each supplied key only in the key field.\n\n")
        return replace_once(source, marker, instruction + marker)
    if arm in ("blind", "scope"):
        source = replace_once(source, ASSERTION, "")
    if arm == "scope":
        marker = "Typical cases: the request"
        source = replace_once(source, marker, SCOPE + "\n" + marker)
    elif arm in ("route", "intent", "recovery"):
        marker = {"route": "3. `intent`:", "intent": "Then `hand_off`:", "recovery": "2. `cause`:"}[arm]
        extra = {"route": CAUSE, "intent": INTENT, "recovery": RECOVERY}[arm]
        if "const CHECK = " in source:
            marker = marker.replace(chr(96), chr(92) + chr(96))
        source = replace_once(source, marker, extra + "\n\n" + marker)
    return source


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("arm", choices=["route", "intent", "blind", "scope", "recovery", "standalone", "ranked"])
    args = parser.parse_args()
    print(variant(args.source.read_text(), args.arm), end="")
