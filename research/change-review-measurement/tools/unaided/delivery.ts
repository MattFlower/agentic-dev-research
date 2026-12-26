const observe = async (first: string, second: string, head: string) => {
  const bare = await githubFixture();
  const f = start(async (s) => {
    const role = roleOf(s);
    if (role === "triage") return { structured: triage({ suggested_profile: "quick" }) };
    if (role === "review") {
      if (first === "advanced") await advanceBase(bare, "base.txt", "new base\n");
      return { structured: approve };
    }
    return { files: { "farewell.txt": "goodbye\n" } };
  });
  registerGithub(f, bare);
  // Hold the first push at the server, after any merge is complete and recorded, and stop there.
  const hook = join(bare, "hooks/pre-receive"), held = join(home, "push-held"), release = join(home, "push-release");
  writeFileSync(hook, `#!/bin/sh\ngrep -q refs/heads/limitless || exit 0\ntouch '${held}'\nwhile ! test -f '${release}'; do sleep 0.05; done\nexit 1\n`, { mode: 0o755 });
  const run = await f.createRun({ repo: "test/repo", prompt: "Add farewell", profile: "quick" });
  const limit = Date.now() + 30_000;
  while (!existsSync(held)) {
    if (Date.now() > limit) throw new Error(`never pushed: ${f.store.getRun(run.id)?.error}`);
    await Bun.sleep(10);
  }
  await f.stop();
  writeFileSync(release, "");
  writeFileSync(hook, "#!/bin/sh\nexit 0\n", { mode: 0o755 });
  const cwd = f.store.getRunState<RunState>(run.id)?.worktreePath;
  if (!cwd) throw new Error("missing worktree");
  if (head === "amended") {
    writeFileSync(join(cwd, "farewell.txt"), "unreviewed amendment\n");
    await sh(["git", "add", "farewell.txt"], { cwd });
    await sh(["git", "commit", "--amend", "--no-edit", "-q"], { cwd });
  }
  if (second === "advanced") await advanceBase(bare, "later.txt", "later base\n");
  f.store.close();
  const resumed = start(() => { throw new Error("no agent expected"); });
  const status = await waitFor(resumed, run.id, ["succeeded", "failed", "needs_human"]);
  if (status !== "succeeded") console.log("ended", first, second, head, status, resumed.store.getRun(run.id)?.error);
  return status === "succeeded";
};
