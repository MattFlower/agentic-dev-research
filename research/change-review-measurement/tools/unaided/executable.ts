const observe = async (content: string, change: string) => {
  await factory("config", "core.filemode", "true");
  const file = { text: "tool.sh", image: "icon.png", "opaque without NUL": "tool.com", "opaque with NUL": "tool.dat" }[content] as string;
  const bytes = (v: number) =>
    content === "text" ? `#!/usr/bin/env bash\necho ${v}\n`
    : content === "image" ? mediaFixture("png", v)
    : Buffer.from([0xcd, content === "opaque with NUL" ? 0 : 0x20, 0xff, v + 1]);
  const path = join(work, file);
  if (change !== "added executable") {
    writeFileSync(path, bytes(0));
    chmodSync(path, change === "edited while executable" ? 0o755 : 0o644);
    await commitAll(work, "before");
  }
  const revision = await headSha(work);
  if (change !== "made executable") writeFileSync(path, bytes(1));
  chmodSync(path, 0o755);
  await commitAll(work, "after");
  return (await diffSince(work, revision)).binaryPaths?.includes(file) ?? false;
};
