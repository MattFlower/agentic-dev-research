// Copy only into an isolated Tempest build as an example for the offline audit.
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::PathBuf;
use tempest_core::change_review::{EvalPairCapture, ReviewReport, snapshot};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<PathBuf> = std::env::args_os().skip(1).map(PathBuf::from).collect();
    let [repo, report_path, capture_path, source, out] = args.as_slice() else {
        return Err("expected repository, report, capture, snapshot and new output path".into());
    };
    let report: ReviewReport = serde_json::from_slice(&fs::read(report_path)?)?;
    let capture: EvalPairCapture = serde_json::from_slice(&fs::read(capture_path)?)?;
    let mut saved: snapshot::ReviewSnapshot = serde_json::from_slice(&fs::read(source)?)?;
    if report.id != capture.report_id
        || report.head != capture.head
        || report.base != capture.base
        || capture.split != "dev"
        || report.reviewed_tree.is_none()
    {
        return Err("inconsistent development capture".into());
    }
    snapshot::augment_snapshot_for_eval_capture(
        repo,
        report.reviewed_tree.as_deref(),
        &capture,
        &mut saved,
    )?;
    let mut opts = OpenOptions::new();
    opts.write(true).create_new(true);
    #[cfg(unix)]
    std::os::unix::fs::OpenOptionsExt::mode(&mut opts, 0o600);
    opts.open(out)?.write_all(&serde_json::to_vec(&saved)?)?;
    Ok(())
}
