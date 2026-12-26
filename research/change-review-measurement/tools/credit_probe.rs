// Disposable Tempest example. Uses the native evaluator, dev cases only, saved reports only.
use serde::Serialize;
use std::collections::BTreeSet;
use std::path::Path;
use tempest_core::change_review::{ReviewReport, Tier, eval};

#[derive(Default, Serialize)]
#[serde(rename_all = "camelCase")]
struct Basis {
    named: usize,
    location_only: usize,
    missed: usize,
}

impl Basis {
    fn record(&mut self, any: bool, named: bool) {
        if named {
            self.named += 1;
        } else if any {
            self.location_only += 1;
        } else {
            self.missed += 1;
        }
    }
    fn matched(&self) -> usize {
        self.named + self.location_only
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    assert_eq!(args.len(), 5, "cases labels reports ids");
    let cases = eval::load_cases(&std::fs::read_to_string(&args[1]).unwrap()).unwrap();
    let labels = eval::load_labels(&std::fs::read_to_string(&args[2]).unwrap()).unwrap();
    let mut ids: BTreeSet<_> = args[4].split(',').collect();
    let mut rows = Vec::new();
    let (mut fix, mut shown, mut reported) = (Basis::default(), Basis::default(), Basis::default());
    let mut reviews = 0;
    for case in &cases {
        if !ids.remove(case.id.as_str()) {
            continue;
        }
        assert_eq!(case.split.as_deref(), Some("dev"));
        let path = Path::new(&args[3]).join(format!("{}.1.json", case.id));
        let report: ReviewReport = serde_json::from_slice(&std::fs::read(path).unwrap()).unwrap();
        let judged = labels.get(&case.id).map(Vec::as_slice).unwrap_or_default();
        let native = eval::grade(case, judged, &report);
        let before = (fix.matched(), shown.matched(), reported.matched());
        reviews += 1;
        for (index, defect) in case.defects.iter().enumerate() {
            if !defect.required {
                continue;
            }
            let mut matches = Vec::new();
            let mut hit = [false; 3];
            let mut named = [false; 3];
            for f in &report.findings {
                if !eval::is_defect(case, judged, f, index) {
                    continue;
                }
                // An exact title label takes precedence over proximity, as in eval::is_defect.
                let by_title = judged
                    .iter()
                    .any(|j| j.file == f.file && j.titles.contains(&f.title));
                let first = match f.tier {
                    Tier::Fix => 0,
                    Tier::Ask => 1,
                    Tier::FollowUp | Tier::Withheld => 2,
                };
                for level in first..3 {
                    hit[level] = true;
                    named[level] |= by_title;
                }
                matches.push(serde_json::json!({
                    "id": f.id, "tier": f.tier, "named": by_title, "paired": f.corroborated
                }));
            }
            fix.record(hit[0], named[0]);
            shown.record(hit[1], named[1]);
            reported.record(hit[2], named[2]);
            rows.push(serde_json::json!({"case":case.id, "index":index, "matches":matches}));
        }
        assert_eq!(fix.matched() - before.0, native.found_fix);
        assert_eq!(shown.matched() - before.1, native.found_shown);
        assert_eq!(reported.matched() - before.2, native.found_reported);
    }
    assert!(ids.is_empty(), "Missing dev cases");
    println!(
        "{}",
        serde_json::to_string_pretty(&serde_json::json!({
            "reviews":reviews, "fix":fix, "shown":shown, "reported":reported, "rows":rows
        }))
        .unwrap()
    );
}
