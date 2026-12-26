import { test } from "bun:test";
import { backendChecks, runChecks } from "../scripts/smoke.ts";
import { MODELS, PROVIDERS } from "../src/router/catalog.ts";
const observe = async (kind: string, setting: string, models: string) => {
  const provider = PROVIDERS.find((p) => p.id === (kind === "decisions" ? "typesafe" : "omlx"));
  const model = MODELS.find((m) => m.provider === provider?.id);
  if (!provider || !model) throw new Error("missing fixture");
  const cn = { ...model, origin: "CN", baseOrigin: "CN" };
  const us = { ...model, id: `${model.id}-us`, origin: "US", baseOrigin: "US", price: { input: 100, output: 100 } };
  const calls: string[] = [];
  const check = async (target: { modelId: string }) => { calls.push(target.modelId); return { status: "pass" as const }; };
  const checks = backendChecks({ [provider.apiKeySecret ?? ""]: "key" }, (async () => new Response("")) as unknown as typeof fetch,
    (_h, target) => check(target), (target) => check(target),
    { providers: [provider], models: models === "CN only" ? [cn] : [cn, us] },
    // @ts-ignore the defective version takes no exclusions
    setting === "CN" ? ["CN"] : undefined,
  ).filter((c) => c.name.includes(kind));
  if (checks.length !== 1) throw new Error("wrong check");
  await runChecks(checks);
  return calls.includes(cn.id);
};
