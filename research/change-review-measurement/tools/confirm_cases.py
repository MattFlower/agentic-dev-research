"""Construct dev-only, hash-pinned examples. Keep test outcomes out of all prompt inputs."""
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from scope_fixtures import source, execute


PINS = {
    "routing": ("044", "src/router/router.ts", "485c5c64174b3b9032b1551759fb08d31a8191dd55c569f69277aba70d476df6"),
    "deploy": ("079", "src/cli/service.ts", "1c764ba89a23228f63f73bf58bbad7959a3e470a152a2041a3a6a4b24bb6076e"),
    "text": ("082", "src/git/repos.ts", "4370179008cd41a7c734a5c992a3465595fb3e5d43121eff7e2763d438f8acd8"),
    "logs": ("097", "src/integrations/ci-classifier.ts", "71b01c6582e73706c0f4c2ef1afb71fa6294f259bb9da8dfcb791a0c765b0825"),
    "poll": ("097", "src/integrations/github-poller.ts", "585d4ad99baec6f1ee261a590bbb2cb65df1881d01c1b3e50db29fabe38c277a"),
    "retired": ("099", "src/router/retired.ts", "d1145bb56a1e4abf61e541e9a94b2921bc1b15a9d56bc0723c81e9c815694ee9"),
    "draft": ("128", "src/db/store.ts", "b9e878773c189f9f64dc4169f513da88799f4acb72dea6d23370c0afa1f4d8eb"),
}


@dataclass(frozen=True)
class Case:
    request: str
    lead: str
    other: str
    same: str
    trap: str
    complete: str
    first: tuple[str, str]
    second: tuple[str, str]
    test: str

    def version(self, state):
        edits = {"complete": (), "partial": (self.second,), "both": (self.first, self.second),
                 "reverse": (self.first,)}
        body = self.complete
        for old, new in edits[state]:
            if body.count(old) != 1 or old == new:
                raise ValueError("Changed edit anchor")
            body = body.replace(old, new)
        return body


def cases(dev, repo):
    def lines(name, start, end):
        return source(dev, repo, name, PINS)(start, end)

    return {
        "routing": Case(
            "A routing revision covers policy and provider priority. Wake queued callers on an edit "
            "and give later callers a fresh signal. Reads must have no side effects.",
            "Replacing an existing policy cell leaves the old routing revision active for queued calls.",
            "An operator changes only the preferred provider order while work waits. "
            "The queue still sees a live signal for its old selection.",
            "A waiter subscribed before the policy cell edit never receives an abort for the previous revision.",
            "Taking a second read of policyRevision can return the same signal. Each read needs its own revision.",
            """
type Role = string;
type Policy = Record<string, Record<string,string>>;
class Router {
  policy: Policy = {build:{small:"x"}};
  preferProviders = ["a","b"];
  policyChange = new AbortController();
  changedCells = new Set<string>();
""" + lines("routing", 69, 96) + "}\n",
            (lines("routing", 89, 90), lines("routing", 89, 89)),
            (lines("routing", 94, 95), lines("routing", 94, 94)),
            """
function check(prefer) {
  const r=new Router(), old=r.policyRevision;
  const stable=r.policyRevision===old && !old.aborted;
  if(prefer) r.setPreferProviders(["b","a"]); else r.setPolicy({build:{small:"y"}});
  return [old.aborted && old!==r.policyRevision,
          stable && !r.policyRevision.aborted && (prefer?r.preferProviders[0]==="b":r.policy.build.small==="y")];
}
const a=check(false), b=check(true);
finish(a[0], b[0], a[1] && b[1]);
"""),
        "deploy": Case(
            "Run deploy checks under one lease. Give the full test suite 30 minutes, lint and types ten. "
            "The optional smoke run stays outside the lease with its usual 15 minutes. Timeouts are in ms.",
            "A 24-minute full test run times out during deployment.",
            "A 12-minute smoke run also hits the shortened timeout after the lease is released.",
            "The full suite cannot take 24 minutes because its deploy timeout fires sooner.",
            "A typecheck that needs 12 minutes can time out. Extend the test budget to it too.",
            """
async function deploy(smoke:boolean, gate:any, withGateLease:any, lease:any) {
  const GATES = [["bun","lint"],["bun","types"],["bun","test"]];
  const SMOKE = ["bun","smoke"];
""" + lines("deploy", 481, 488) + "}\n",
            ("1_800_000", "1_200_000"), ("900_000", "600_000"),
            """
async function observe(on) {
  const x={}; let leased=false;
  await deploy(on, ([_,name],ms)=>{x[name]=[ms,leased]},async(kind,fn)=>{
    leased=true; await fn(); leased=false;
  },{});
  return x;
}
const x=await observe(true), y=await observe(false);
finish(x.test[0]===1800000 && y.test[0]===1800000, x.smoke[0]===900000,
  !x.smoke[1] && !y.smoke && x.test[1] && ["lint","types"].every(k=>x[k][0]===600000 && x[k][1]));
"""),
        "text": Case(
            "Allow only strictly valid UTF-8 as reviewable text. Reject ASCII control bytes including DEL "
            "except tab, CR, LF and form feed. Legitimate non-ASCII characters must work.",
            "A truncated UTF-8 character is reported as readable text.",
            "A line of ordinary letters followed by byte 127 is also classified as text.",
            "The reader accepts input that ends halfway through the last UTF-8 character.",
            "A document with a form feed is still accepted. Treat that byte as a control too.",
            lines("text", 520, 529), ("fatal: true", "fatal: false"), ("byte === 0x7f || ", ""),
            """
const ok=(...bytes)=>reviewableText(Buffer.from(bytes));
finish(!ok(65,0xe2,0x82) && !ok(0xff), !ok(65,127),
  ok(9,10,12,13,0xc3,0xa9) && !ok(0) && !ok(31) && ok(65,126));
"""),
        "logs": Case(
            "When a verified job has no uploaded log, use the supplied fallback and mark it unavailable. "
            "An optional log 404 is normal. All other 404s and permission errors must still be reported.",
            "An optional log 404 interrupts inspection before the stored fallback can be returned.",
            "The missing optional log leaves the dashboard showing a repository access problem.",
            "Fetching an absent optional log throws instead of letting inspection return the fallback.",
            "If an optional log returns 403 its absence is just as normal. Suppress the access warning then too.",
            """
async function inspect(status:number,optional:boolean) {
  const pr={repo:"demo"},head="rev", warnings:string[]=[];
  const request=async (...args:any[])=>({status,body:"data",rerunRetryAt:undefined});
  const accessProblem=(r:any,repo:string)=>r.status>=400?"access":null;
  const store={setGithubAccess:(repo:string,msg:string,rev:string)=>warnings.push(msg)};
""" + lines("poll", 365, 374).replace("await call(", "await request(")
            + lines("logs", 89, 98).replace("await call(", "await ciCall(")
            + """
  try { return {value:await read("log",optional,"summary"),warnings}; }
  catch { return {value:null,warnings}; }
}
""",
            ("optionalLog && res?.status === 404", "optionalLog && res?.status === 410"),
            (lines("poll", 369, 369), ""),
            """
const a=await inspect(404,true), b=await inspect(404,false), c=await inspect(403,true), d=await inspect(200,true);
finish(a.value?.includes("summary")===true && a.value.includes("404") && (await inspect(410,true)).value===null,a.warnings.length===0,
 [b,c].every(x=>x.value===null && x.warnings.length===1) && d.value==="data" && d.warnings.length===0);
"""),
        "retired": Case(
            "Filter persisted routing chains against the live model and provider catalogs. Report each "
            "unavailable target. Preserve live entries in order and drop groups that become empty.",
            "A persisted group containing only an unknown model remains in the routing chain.",
            "A known model whose provider has disappeared survives next to another live target.",
            "When the only entry refers to a missing model the filter leaves that group in place.",
            "A mixed group still includes the valid sibling after an obsolete model was removed. Drop the entire group.",
            """
type ModelDef = {id:string, provider:string};
type ProviderDef = {id:string};
const parseTarget=(reference:string)=>({modelId:reference});
""" + lines("retired", 4, 26),
            ("if (!reason) return true;", "if (!model || !reason) return true;"),
            (" ?? (model && retiredReason(model.provider, providers))", ""),
            """
const run=(g)=>{
 const missing=[];
 const live=filterRetiredTargets(g,[{id:"a",provider:"up"},{id:"b",provider:"gone"},{id:"c",provider:"up"}],
   [{id:"up"}],(id,why)=>{if(why) missing.push(id)});
 return [live.join(","),missing.join(",")];
};
const [a,x]=run(["absent"]),[b,y]=run(["b|a"]),[c,z]=run(["c|a","a"]);
finish(a==="" && x==="absent",b==="a" && y==="b", c==="c|a,a" && z==="" && run(["absent|a"])[0].split("|").includes("a"));
"""),
        "draft": Case(
            "Wake draft-deferred triggers on a new head, a closed PR or explicit readiness. "
            "Leave unchanged drafts and other skip reasons alone. Clear the reason on a wake.",
            "An open draft becomes ready at the same revision but its deferred trigger stays skipped.",
            "When a still-draft PR moves to another commit its old trigger is never reconsidered.",
            "At the original head, changing isDraft from true to false does not wake the waiting trigger.",
            "The same open draft is still skipped after another poll. Wake it even if nothing changed.",
            """
import { Database } from "bun:sqlite";
class Queue {
  constructor(public db:Database) {}
""" + lines("draft", 1099, 1109) + "}\n",
            ("seen.isDraft === false ? 0 : 1", "1"), ("observed_sha <> ?", "observed_sha IS NULL AND ? IS NOT NULL"),
            """
function status(state,isDraft,head,reason="PR is draft",url="p") {
 const db=new Database(":memory:");
 db.run("CREATE TABLE conflict_triggers(pr_url TEXT,state TEXT,reason TEXT,observed_sha TEXT)");
 db.run("INSERT INTO conflict_triggers VALUES(?, 'skipped', ?, 'a')",[url,reason]);
 new Queue(db).recheckDraftConflictTriggers("p",{state,isDraft,headRefOid:head});
 const r=db.query("SELECT state,reason FROM conflict_triggers").get();
 db.close();
 return r.state==="pending" && r.reason===null ? "wake" : r.state==="skipped" && r.reason===reason ? "skip":"error";
}
finish(status("OPEN",false,"a")==="wake",status("OPEN",true,"b")==="wake",
 status("OPEN",true,"a")==="skip" && status("CLOSED",true,"a")==="wake" &&
 status("OPEN",false,"a","other")==="skip" && status("OPEN",false,"a",undefined,"q")==="skip");
"""),
    }


EXPECTED = {"both": (False, False), "partial": (True, False),
            "reverse": (False, True), "complete": (True, True)}


def calibrate(examples):
    result = {}
    for name, case in examples.items():
        result[name] = {}
        for state, (lead, other) in EXPECTED.items():
            outcome = execute(case.version(state), case.test)
            if outcome != dict(primary=lead, observed=other, guard=True):
                raise ValueError(f"{name} {state}: {outcome}")
            result[name][state] = outcome
    return result


if __name__ == "__main__":
    print(json.dumps(calibrate(cases(*map(Path, sys.argv[1:]))), sort_keys=True, indent=2))
