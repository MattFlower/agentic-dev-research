"""Replay only diagnostic branches of review-119 with simulated process results."""
from hashlib import sha256
import json
import shutil
import subprocess
import tempfile

# Verify the reviewed excerpts before executing any branch. No real probe or subprocess
# from the reviewed code runs. The outer caller's catch is represented by the harness.
FILES = {"harness/codex.ts": "6a4837b63513d094e9c3fdb9d93a214a80eef2bd92b844435766d5e8bdc1e5cc",
         "util/proc.ts": "3b8662af30ee0ea2409b0836826080a92bd9fb2d05c45acb5b20ccafd1bc627b"}

HARNESS = """
const INCONCLUSIVE='unknown', START_FAILED='start', TIMED_OUT='timeout', NOT_ENFORCED='unexpected';
const signal = {aborted:false}, file = 'fictional', deniedRead = () => false;
const result = (reason, code) => reason;
const samples = {
  timeout: {signal:'SIGTERM',exitCode:null,timedOut:true},
  rejected: null,
  returned_error: {stderr:'[spawn error] simulated',exitCode:-2},
  killed: {signal:'SIGTERM',exitCode:null},
  cancelled: {cancelled:true,timedOut:true,signal:'SIGTERM',exitCode:null},
  unexpected_success: {exitCode:0},
};
async function evaluate(sample) {
  const attempt = async () => {
    if (sample === null) throw new Error('simulated start failure');
    return sample;
  };
  async function decide() {
    /* INPUT */
    /* CLASSIFY */
    /* EXIT */
    throw new Error('unhandled sample');
  }
  return decide().catch(error => {
    if (error.message !== 'simulated start failure') throw error;
    return INCONCLUSIVE;
  });
}
const out = {};
for (const [key, value] of Object.entries(samples)) out[key] = await evaluate(value);
console.log(JSON.stringify(out));
"""


def replay(context):
    root = context / "main/snapshots/review-119/src"
    sources = {name: (root / name).read_bytes() for name in FILES}
    for name, digest in FILES.items():
        if sha256(sources[name]).hexdigest() != digest:
            raise ValueError("Changed private diagnostic fixture")
    lines = sources["harness/codex.ts"].decode().splitlines()

    def block(start, stop):
        return "\n".join(lines[start-1:stop])

    original = block(646, 648)
    adjacent = block(660, 663)
    caught = "let proc;\n" + block(655, 659).replace("attempt(file.path, token)", "attempt()")
    if "try {" not in caught or "START_FAILED" not in caught:
        raise ValueError("Unexpected historical handler")
    outcomes = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, invoke, classify in (
            ("original", "const proc = await attempt();", original),
            ("timeout_only", "const proc = await attempt();", adjacent),
            ("catch_only", caught, original),
            ("both", caught, adjacent),
        ):
            program = (HARNESS.replace("/* INPUT */", invoke)
                       .replace("/* CLASSIFY */", classify).replace("/* EXIT */", block(649, 650)))
            out = subprocess.check_output([shutil.which("bun"), "-"], cwd=tmp, input=program, text=True,
                                          timeout=10, env={"HOME": tmp, "TMPDIR": tmp})
            outcomes[name] = json.loads(out)
    return outcomes
