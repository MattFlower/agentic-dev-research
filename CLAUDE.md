# Working in this repository

## What a code review is for

The goal is to find every real bug that a change introduced, and to get
the same list from every run. The owner will fix all of them.

Two questions decide whether a bug belongs on the list:

1. **Is it an actual bug?** The code does something wrong for an input
   or state that can happen. A matter of taste is not a bug.
2. **Did this change cause it?** The change introduced it or made it
   reachable, or the request asked for it to be fixed.

If both answers are yes, it goes on the list and gets fixed.

**Do not ask whether a bug is worth fixing.** Agents keep drifting back
to this, so watch for it. Do not:

- hide, drop or defer a real bug because it is minor, unlikely, or needs
  unusual input or timing
- treat a long list as a problem, when every entry is real and in scope
- add a step that rates bugs so that some can be left out
- measure a review only by its must-fix, major or blocker findings

Severity can set the order of the list. It cannot decide what is on it.

**Scope creep is the thing to prevent.** A real bug that the change did
not cause is out of scope. Do not fix it as part of the change, and do
not mix it into the list. Note it separately if it is worth recording.

When you measure or change a review tool, report these:

- **Completeness:** real bugs from the change that were missed. One that
  was found and then hidden counts as missed.
- **Repeatability:** how far two runs of the same review agree.
- **Scope:** findings that are not bugs, or that the change did not
  cause.
