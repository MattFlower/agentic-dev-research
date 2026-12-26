"""Print an instrumented copy of Tempest change_review/mod.rs for review_eval only."""
import sys
from pathlib import Path

MARK = "    let pairs_found = pairs.len();"
CAPTURE = r"""
    // Offline experiment: copy the actual pairing inputs once, before settlement.
    if let Some(output) = std::env::var_os("PAIRING_CAPTURE") {
        let stem = worktree.parent().unwrap().file_name().unwrap().to_str().unwrap();
        let file = std::path::PathBuf::from(output).join(format!("{stem}.json"));
        let rows: Vec<Vec<_>> = raw.iter().map(|list| list.iter().map(|f| serde_json::json!({
            "title": f.title, "file": f.file, "line": f.line, "failureScenario": f.failure_scenario,
            "focused": f.focused,
        })).collect()).collect();
        let capture = serde_json::json!({
            "prompt": prompt::pairing_prompt(&raw[0], &raw[1]),
            "rows": rows, "mode": pairing_mode, "pairs": pairs,
        });
        let stream = std::fs::File::create_new(file).unwrap();
        serde_json::to_writer(stream, &capture).unwrap();
    }
"""


def instrument(source):
    if source.count(MARK) != 1 or "PAIRING_CAPTURE" in source:
        raise ValueError("Expected one unmodified pairing site")
    return source.replace(MARK, MARK + CAPTURE)


if __name__ == "__main__":
    sys.stdout.write(instrument(Path(sys.argv[1]).read_text()))
