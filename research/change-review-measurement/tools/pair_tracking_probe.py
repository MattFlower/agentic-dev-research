"""Emit a test-only probe for a disposable copy of Tempest 5203e33's decide.rs."""
from pathlib import Path
import sys


def replace_once(text, marker, replacement):
    if text.count(marker) != 1:
        raise ValueError("Unexpected Tempest source: " + marker)
    return text.replace(marker, replacement)


def instrument(source):
    # Copy the two actual functions into the tests module so the production paths
    # remain available for exact comparison. Observe the existing lead selection.
    start = source.index("fn report_one(")
    one = source[start:source.index("\n}", start)+2]
    one = replace_once(one, "fn report_one(", "fn traced_one(")
    one = replace_once(one, "-> Finding {", "-> (Finding, usize) {")
    one = replace_once(one, "\n    Finding {", "\n    (Finding {")
    one = replace_once(one, "\n    }\n}", "\n    }, lead.reviewer)\n}")

    start = source.index("pub fn decide(")
    trace = source[start:source.index("\n}", start)+2]
    trace = replace_once(trace, "pub fn decide(", "fn traced_decide(")
    trace = replace_once(trace, "-> Vec<Finding> {",
                         "-> (Vec<Finding>, Vec<Option<String>>) {\n    let mut trace = Vec::new();")
    trace = replace_once(trace, "findings.push(report_one(&[left, right], reviewer_names));", """
        let (finding, winner) = traced_one(&[left, right], reviewer_names);
        findings.push(finding);
        trace.push(Some(format!("{i}/{j}/{winner}/{}/{}", left.grounded, right.grounded)));
    """)
    trace = replace_once(trace, "    in_order(&mut findings);\n    findings",
                         """    trace.resize(findings.len(), None);
    in_order_tracking(&mut findings, &mut trace);
    (findings, trace)""")
    test = Path(__file__).with_suffix(".rs").read_text()
    marker = "    fn names() -> Vec<String> {"
    return replace_once(source, marker, one + "\n" + trace + "\n" + test + "\n" + marker)


if __name__ == "__main__":
    print(instrument(Path(sys.argv[1]).read_text()), end="")
