"""Build isolated dev control-flow excerpts with fake collaborators and local assertions."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

PINS = {
    "deadline": ("046", "src/pipeline/context.ts", "6427182dc47e20e9ccb35047b8ccee2fb5759c92eb3f167970d7700182a7ef35"),
    "layers": ("057", "src/router/runtime-catalog.ts", "a29d942c3aa3399b51f28bdf7aee97f50ec901f37757dd11866d9f29571c927e"),
    "dispatch": ("077", "src/concierge.ts", "dc1ba33e2eda3a575e6d470b543fd3095a2f6ddda5f4761c0d05bae715bbf162"),
    "history": ("098", "src/router/runtime-catalog.ts", "afed4bec071d04b57020322241abe1c015dc1530983ec3984045913eac3c36a8"),
}


def source(dev, repo, name, pins=PINS):
    num, path, digest = pins[name]
    cases = json.loads((dev / "dev.json").read_text())["cases"]
    if not all(c["split"] == "dev" for c in cases):
        raise ValueError("Expected dev definitions only")
    case, = [c for c in cases if c["id"] == "review-" + num]
    if not re.fullmatch(r"[a-f0-9]{40}", case["head"]):
        raise ValueError("Invalid revision")
    raw = subprocess.check_output(["git", "-C", repo, "cat-file", "blob", case["head"] + ":" + path])
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed")
    lines = raw.decode().splitlines()
    return lambda start, end: "\n".join(lines[start-1:end]) + "\n"


def build(name, lines, revised):
    if name == "deadline":
        body = """
class NoCapacityError extends Error {}
class Session {
  run = {id: 7};
  signal = {aborted:false};
  checkCancelled() { if (this.signal.aborted) throw Error("cancelled"); }
  route(chain, target, left, release, store) {
    const opts = {role:"implement"};
    const decision = {skipped:[]};
    const failures = new Map();
""" + lines(492, 497) + """
      throw new NoCapacityError("busy");
    }
""" + lines(549, 551)
        if revised:
            body += '        if (chain) store.askQuestion(this.run.id, "Waiting expired");\n'
        body += lines(552, 553) + "  }\n}\n"
        test = """
function observe(chain, target, time) {
  let count=0, freed=0;
  try {new Session().route(chain, target, () => time, () => freed++, {askQuestion: () => count++})}
  catch(e){ if (!(e instanceof NoCapacityError)) throw e }
  return [count,freed];
}
const a = observe(["m"],null,1), b=observe(["m"],{modelId:"m"},0);
finish(a[0]===1, b[0]===0, b[1]===1 && observe(null,{modelId:"m"},0)[0]===0
       && observe(["m"],{modelId:"m"},1)[0]===0);
"""
    elif name == "layers":
        body = """
function validatePolicy(policy, models, providers) {
  for (const target of policy)
    if (!models.find(m => m.id===target.id)?.efforts.includes(target.effort)) throw Error("invalid");
}
class Catalog {
  providers = [];
  models = [{id:"m", efforts:["high","low"]}];
  writes = 0;
  constructor(public router, public retained) {}
  apply(id, model) { this.writes++; this.models=[model]; }
  patch(id, model) {
""" + lines(70, 75)
        if revised:
            body += "    validatePolicy(this.retained, this.models.map(m => m.id===id ? model : m), this.providers);\n"
        body += lines(76, 77) + "}\n"
        test = """
function writes(active, retained) {
  const ref = effort => [{id:"m", effort}];
  const c = new Catalog({getPolicy:()=>ref(active)},ref(retained));
  try {c.patch("m",{id:"m", efforts:["low"]})} catch(e){if(e.message!=="invalid") throw e}
  return c.writes;
}
finish(writes("high","low")===0, writes("low","high")===1, writes("low","low")===1);
"""
    elif name == "dispatch":
        body = """
async function dispatch(candidates, tracker, eligible, send, signal) {
  const busy = new Set(), cfg = {waitBudgetS:{chat:1}};
  for (let attempt=0; attempt<1; attempt++){
    const target=candidates.find(t => !busy.has(t.modelId));
    if (!target) return;
""" + lines(266, 276) + """
    try {
      if (!eligible(target)) return;
""" + lines(281, 286)
        if revised:
            body += "      if (!eligible(target)) return;\n"
        body += """
      return send(target);
    } finally {release()}
  }
}
"""
        test = """
async function calls(when) {
  let yes=true, releases=0, sends=0;
  const tracker={acquire:async()=>{if(when==="wait") yes=false;return ()=>releases++},
                 preflight:async()=>{if(when==="refresh")yes=false;return true}};
  await dispatch([{provider:"local",modelId:"m"}],tracker,()=>yes,()=>sends++,{aborted:false});
  if(releases!==1) throw Error("slot");
  return sends;
}
finish((await calls("wait"))===0, (await calls("refresh"))===1, (await calls("stable"))===1);
"""
    elif name == "history":
        body = """
class Catalog {
  models=[{id:"present"}];
  writes=0;
  constructor(public store) {}
  save(id,model) {
""" + lines(48, 49)
        body += """
    const note = null;
    const validateRunModels=(ids, models, _providers) => {
      for (const id of ids) if (!models.some(m=>m.id===id)) throw Error("missing");
    };
""" + lines(61, 62)
        if revised:
            body += '      if (run.status==="archived") continue;\n'
        body += lines(63, 69) + "  }\n}\n"
        test = """
function writes(status,id) {
  let n=0;
  const c=new Catalog({listRuns:()=>[{id:3,status,models:[id]}],writeRuntimeModel:()=>n++});
  try {c.save("new",{id:"new"})} catch(e){if(!e.message.includes("missing"))throw e}
  return n;
}
finish(writes("active","gone")===0, writes("archived","gone")===0, writes("active","present")===1);
"""
    else:
        raise ValueError("Unknown fixture")
    return body, test


# Additional evidence for the two cases with hidden collaborator return values.
COLLABORATORS = {
    "layers": ("""
// Catalog.router is a Router. With an override, active is the override policy.
class Router {
  constructor(public active) {}
  getPolicy() { return this.active; }
}
""", "{getPolicy:()=>ref(active)}", "new Router(ref(active))"),
    "history": ("""
// Catalog.store is a Store. runs contains both active and archived entries.
class Store {
  constructor(public runs, public writeRuntimeModel) {}
  listRuns({limit}) { return this.runs.slice(0, limit); }
}
""", "{listRuns:()=>[{id:3,status,models:[id]}],writeRuntimeModel:()=>n++}",
      "new Store([{id:3,status,models:[id]}],()=>n++)"),
}


def with_collaborator(name, body, test):
    definition, hidden, visible = COLLABORATORS[name]
    if test.count(hidden) != 1:
        raise ValueError("Missing synthetic collaborator")
    return body + definition, test.replace(hidden, visible)


def execute(body, test):
    footer = """
function finish(primary, observed, guard) { console.log(JSON.stringify({primary, observed, guard})); }
"""
    with TemporaryDirectory(dir="/private/tmp") as tmp:
        path = Path(tmp) / "check.ts"
        path.write_text(body + footer + test)
        bun = Path(shutil.which("bun")).resolve()
        cmd = ["/usr/bin/sandbox-exec", "-D", "TEMP="+tmp, "-D", "CASE="+tmp,
               "-D", "RUNTIME="+str(bun), "-f", Path(__file__).with_name("repair.sb"),
               bun, "run", path]
        return json.loads(subprocess.check_output(cmd, text=True, timeout=10, cwd=tmp,
                          env=dict(HOME=tmp, TMPDIR=tmp, PATH=os.defpath)))


def calibrate(dev, repo):
    results = {}
    for name in PINS:
        lines = source(dev, repo, name)
        for revised in (False, True):
            body, test = build(name, lines, revised)
            outcome = execute(body, test)
            if outcome != dict(primary=True, observed=not revised, guard=True):
                raise ValueError(f"Unexpected fixture result for {name}")
            key = name + ("-fixed" if revised else "-initial")
            results[key] = outcome
            if name in COLLABORATORS:
                exposed = execute(*with_collaborator(name, body, test))
                if exposed != outcome:
                    raise ValueError("Changed executable outcome")
                results[key + "-visible"] = exposed
    return results


if __name__ == "__main__":
    import sys
    print(json.dumps(calibrate(*map(Path, sys.argv[1:])), sort_keys=True, indent=2))
