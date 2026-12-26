
// Append to change_review/mod.rs in a disposable Tempest checkout.
#[test]
fn frontier_pair_replay() {
    let root = std::path::PathBuf::from(std::env::var_os("PAIR_TRIAL").unwrap());
    let packets: Vec<Value> =
        serde_json::from_slice(&std::fs::read(root.join("packets.json")).unwrap()).unwrap();
    let names = vec!["Claude".to_string(), "Codex".to_string()];
    let mut swapped = 0;
    let mut count = 0;
    assert_eq!(packets.len(), 50);
    for p in packets {
        let rows = |key: &str| {
            p[key].as_array().unwrap().iter().map(|r| RawFinding {
                title: r["title"].as_str().unwrap().to_string(),
                file: r["file"].as_str().unwrap().to_string(),
                line: r["line"].as_u64().unwrap() as usize,
                failure_scenario: r["failureScenario"].as_str().unwrap().to_string(),
                focused: r["focused"].as_bool().unwrap(),
                ..Default::default()
            }).collect::<Vec<_>>()
        };
        let a = rows("a");
        let b = rows("b");
        assert!(prompt::pairing_prompt(&a, &b) == p["prompt"].as_str().unwrap());
        // Acceptance only depends on indices. No historical evidence is synthesized here.
        let assess_rows = |raw: Vec<RawFinding>, reviewer| {
            raw.into_iter().map(|raw| decide::Assessed {
                raw, reviewer, file: None, severity: Severity::Major, in_change: true,
                on_written_line: true, grounded: false, rule_verified: false, withheld: None,
            }).collect::<Vec<_>>()
        };
        let a = assess_rows(a, 0);
        let b = assess_rows(b, 1);
        let parsed = parse_pairs(p["reply"].as_str().unwrap()).unwrap();
        let expected: Vec<(usize, usize)> = serde_json::from_value(p["indices"].clone()).unwrap();
        assert_eq!(parsed, expected);
        let (_, trace) = decide::decide_tracking(&a, &b, &parsed, &names);
        let mut got: Vec<_> = trace.iter().map(|t| (t.slot_a, t.slot_b)).collect();
        got.sort();
        let mut sorted = expected;
        sorted.sort();
        assert_eq!(got, sorted);
        count += got.len();
        // For changed links only, replay the two possible A grounding states.
        // The Python scorer checks both major leads and the focused singleton.
        for entry in p["changes"].as_array().unwrap() {
            let i = entry[0].as_u64().unwrap() as usize;
            let j = entry[1].as_u64().unwrap() as usize;
            assert!(got.contains(&(i, j)) && b[j].raw.focused);
            for grounded in [false, true] {
                let mut left = a[i].clone();
                left.grounded = grounded;
                let (findings, tracks) = decide::decide_tracking(
                    &[left], &b[j..=j], &[(0, 0)], &names);
                assert_eq!(findings[0].tier, Tier::Fix);
                assert_eq!(tracks[0].lead_reviewer, if grounded { 0 } else { 1 });
            }
            swapped += 1;
        }
    }
    println!("50 replies, {count} accepted links, {swapped} changed links");
}
