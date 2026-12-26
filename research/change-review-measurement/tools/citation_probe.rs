//! Build as a tempest-core example in a disposable source copy. The caller
//! supplies one isolated dev checkout and its citations via standard input.
use serde::Deserialize;
use std::path::{Path, PathBuf};
use tempest_core::change_review::{decide::Sources, scope::ChangeScope};

#[derive(Deserialize)]
struct Sample {
    base: String,
    head: String,
    request: String,
    citations: Vec<(String, String)>,
}

fn main() {
    let sample: Sample = serde_json::from_reader(std::io::stdin()).unwrap();
    let root = PathBuf::from(std::env::args_os().nth(1).unwrap());
    let git = Path::new("git");
    let scope = ChangeScope::collect(&root, git, Some(&sample.base)).unwrap();
    assert_eq!(scope.base, sample.base);
    assert_eq!(scope.head, sample.head);
    let mut sources = Sources::new(&scope);
    let mut answers = Vec::new();
    for (source, text) in sample.citations {
        let request = Some(sample.request.as_str());
        let result = sources.verify_citation(Some(git), &source, &text, request);
        assert_eq!(result.0, sources.has_quote(&source, &text, request));
        answers.push(result);
    }
    serde_json::to_writer(std::io::stdout(), &answers).unwrap();
}
