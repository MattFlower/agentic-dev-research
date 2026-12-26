#[test]
fn measured_pair_tracking() {
    let dir = repository();
    let scope = scope(dir.path());
    let mut sources = Sources::new(&scope);
    let mut make = |reviewer| assess(
        &mut sources, finding(Consequence::WrongResult, Trigger::NormalUse), reviewer, true);
    let mut a = vec![make(0), make(0), make(0)];
    let mut b = vec![make(1), make(1), make(1)];
    // Identical title, line, scenario and file for the two paired leads.
    // The wrong evidence belongs to a different side in each pair.
    a[0].grounded = false;
    b[1].grounded = false;
    a[0].raw.evidence = "missing A".to_owned();
    b[1].raw.evidence = "missing B".to_owned();
    let pairs = [(99, 0), (0, 0), (0, 2), (2, 0), (1, 1)];
    let mut stock = decide(&a, &b, &pairs, &names());
    let (mut traced, trace) = traced_decide(&a, &b, &pairs, &names());
    assert_eq!(stock, traced);
    assert_eq!(traced.len(), 4);
    assert!(traced[..2].iter().all(|f| f.grounded && f.corroborated));
    assert_eq!(traced[0].failure_scenario, traced[1].failure_scenario);
    assert_eq!(trace[0].as_deref(), Some("0/0/1/false/true"));
    assert_eq!(trace[1].as_deref(), Some("1/1/0/true/false"));
    assert_eq!(&trace[2..], &[None, None]);

    let mut ids: Vec<_> = traced.iter().map(|f| Some(f.id.clone())).collect();
    let checks = HashMap::from([
        ("F1".to_owned(), check(Holds::Yes, Cause::NewPath, Intent::None)),
        ("F2".to_owned(), check(Holds::Yes, Cause::Change, Intent::None)),
        ("F3".to_owned(), check(Holds::No, Cause::Change, Intent::None)),
        ("F4".to_owned(), check(Holds::Yes, Cause::Change, Intent::None)),
    ]);
    let old_count = settle(&mut stock, checks.clone(), &HashSet::new());
    let new_count = settle_tracking(&mut traced, &mut ids, checks, &HashSet::new());
    assert_eq!(old_count, new_count);
    assert_eq!(stock, traced);
    assert_eq!(serde_json::to_vec(&stock).unwrap(), serde_json::to_vec(&traced).unwrap());
    // Same join as Tempest's harm-stage tracking after settlement.
    let final_ids: HashMap<_, _> = traced.iter().zip(ids)
        .filter_map(|(f, old)| Some((old?, f.id.clone()))).collect();
    assert_eq!(final_ids["F2"], "F1");
    assert_ne!(final_ids["F1"], "F1");
    assert_eq!(traced.iter().find(|f| f.id == final_ids["F1"]).unwrap().tier, Tier::Ask);
    assert_eq!(traced[0].tier, Tier::Fix);
}

#[test]
fn measured_pair_tracking_keeps_identity_when_all_text_matches() {
    let dir = repository();
    let scope = scope(dir.path());
    let mut sources = Sources::new(&scope);
    let mut make = |reviewer| assess(
        &mut sources, finding(Consequence::WrongResult, Trigger::NormalUse), reviewer, true);
    let a = vec![make(0), make(0)];
    let b = vec![make(1), make(1)];
    let pairs = [(1, 0), (0, 1)];
    let (findings, keys) = traced_decide(&a, &b, &pairs, &names());
    assert_eq!(findings, decide(&a, &b, &pairs, &names()));
    assert_eq!(keys[0].as_deref(), Some("1/0/1/true/true"));
    assert_eq!(keys[1].as_deref(), Some("0/1/1/true/true"));
    let (alone, keys) = traced_decide(&a, &b, &[], &names());
    assert_eq!(alone, decide(&a, &b, &[], &names()));
    assert_eq!(keys, [None, None, None, None]);
}
