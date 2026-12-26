// Append to change_review/mod.rs in a disposable archive before running this test.
// Only the message content is supplied to the native parsers. No CLI/network calls.
#[test]
fn replay_local_output() {
    // Only indices and response order matter for one-to-one acceptance.
    // Synthetic fields deliberately do not simulate evidence or settlement.
    fn reviewer(prompt: &str, side: char, reviewer: usize) -> Vec<decide::Assessed> {
        let prefix = format!("- {side}");
        let mut rows = Vec::new();
        for line in prompt.lines().filter_map(|s| s.strip_prefix(&prefix)) {
            let slot = line.split_once(':').unwrap().0.parse::<usize>().unwrap();
            assert_eq!(slot, rows.len() + 1);
            rows.push(decide::Assessed {
                raw: RawFinding::default(),
                reviewer,
                file: None,
                severity: Severity::Major,
                in_change: true,
                on_written_line: true,
                grounded: true,
                rule_verified: false,
                withheld: None,
            });
        }
        assert!(!rows.is_empty());
        rows
    }
    let root = std::path::PathBuf::from(std::env::var_os("REPLAY_ROOT").unwrap());
    let export: Value =
        serde_json::from_slice(&std::fs::read(std::env::var_os("REPLAY_EXPORT").unwrap()).unwrap())
            .unwrap();
    let model = export["model_id"].as_str().unwrap();
    let mut checked = 0;
    for (dir, run) in export["runs"].as_object().unwrap() {
        let expected = match run["stage"].as_str().unwrap() {
            "harm" => 18,
            "pairing-unmerged" => 7,
            "pairing" => 16,
            "postcheck" => continue, // Research-only format. No equivalent production parser.
            _ => panic!("Unexpected stage"),
        };
        assert!(dir.chars().all(|c| c.is_ascii_alphanumeric() || c == '-'));
        let mut files = 0;
        let mut items = 0;
        let mut unusable = 0;
        let mut additional_links = 0;
        let mut omitted_links = 0;
        let mut different = 0;
        let mut duplicate_ratings = 0;
        let mut conflicting_ratings = 0;
        for entry in std::fs::read_dir(root.join(dir)).unwrap() {
            let path = entry.unwrap().path();
            if path.extension().and_then(|x| x.to_str()) != Some("json") {
                continue;
            }
            files += 1;
            let v: Value = serde_json::from_slice(&std::fs::read(&path).unwrap()).unwrap();
            let parsed = &v["parsed"];
            let usable = parsed["usable"].as_bool().unwrap();
            if !usable {
                unusable += 1;
                if let Some(raw) =
                    v["call"]["response"]["choices"][0]["message"]["content"].as_str()
                {
                    if run["stage"] == "harm" {
                        if parse_harms(raw).is_err() {
                            continue;
                        }
                    } else {
                        assert!(parse_pairs(raw).is_err());
                        continue;
                    }
                } else {
                    continue;
                }
            }
            let response = &v["call"]["response"];
            assert_eq!(response["model"], model);
            let raw = response["choices"][0]["message"]["content"]
                .as_str()
                .unwrap();
            if run["stage"] == "harm" {
                let got = parse_harms(raw).expect("Native harm parse failed");
                let ratings = parsed["ratings"].as_object().unwrap();
                // Production applies answers in order. The harness retains the first.
                let mut applied = std::collections::HashMap::new();
                for a in &got {
                    let key = a.key.trim().to_uppercase();
                    let rating = serde_json::to_value(a.harm).unwrap();
                    if usable {
                        assert_eq!(ratings.get(&key), Some(&rating));
                        assert!(!a.because.trim().is_empty());
                    }
                    if let Some(old) = applied.insert(key, rating.clone()) {
                        assert!(!usable);
                        duplicate_ratings += 1;
                        conflicting_ratings += usize::from(old != rating);
                    }
                }
                if usable {
                    assert_eq!(applied.len(), ratings.len());
                }
                items += applied.len();
            } else {
                let got = parse_pairs(raw).expect("Native pair parse failed");
                let prompt = v["prompt"].as_str().unwrap();
                let (_, accepted) = decide::decide_tracking(
                    &reviewer(prompt, 'A', 0),
                    &reviewer(prompt, 'B', 1),
                    &got,
                    &["A".to_owned(), "B".to_owned()],
                );
                let actual: std::collections::BTreeSet<_> = accepted
                    .into_iter()
                    .map(|pair| {
                        [
                            format!("A{}", pair.slot_a + 1),
                            format!("B{}", pair.slot_b + 1),
                        ]
                    })
                    .collect();
                let expected: std::collections::BTreeSet<[String; 2]> =
                    serde_json::from_value(parsed["pairs"].clone()).unwrap();
                if run["stage"] == "pairing-unmerged" && parsed["rejected"] == 0 {
                    assert_eq!(actual, expected);
                }
                if actual != expected {
                    println!("{dir} {} native only: {:?}, harness only: {:?}",
                        path.file_stem().unwrap().to_string_lossy(),
                        actual.difference(&expected).collect::<Vec<_>>(),
                        expected.difference(&actual).collect::<Vec<_>>());
                }
                different += usize::from(actual != expected);
                additional_links += actual.difference(&expected).count();
                omitted_links += expected.difference(&actual).count();
                items += actual.len();
            }
        }
        assert_eq!(files, expected);
        assert_eq!(run["telemetry"]["calls"], files);
        if duplicate_ratings > 0 {
            println!("{dir} duplicate ratings: {duplicate_ratings}, conflicting: {conflicting_ratings}");
        }
        println!(
            "{dir} replies: {files}, unusable: {unusable}, native items: {items}, different sets: {different}, native only: {additional_links}, harness only: {omitted_links}"
        );
        checked += files - unusable;
    }
    assert!(checked > 0);
}
