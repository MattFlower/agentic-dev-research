// Parse historical test source as data. Never load a test module.
import {readFileSync} from "node:fs";
import {createRequire} from "node:module";
const {parse} = createRequire(process.argv[2] + "/package.json")("@babel/parser");
const files = JSON.parse(readFileSync(0, "utf8"));
const result = [];
const families = process.argv[3] === "--families";
for (const [path, source] of Object.entries(files)) {
  const tree = parse(source, {sourceType: "module", plugins:["typescript"]});
  const imports = tree.program.body.filter(n=>n.type==="ImportDeclaration").map(n=>n.source.value);
  function walk(node, groups) {
    if (node === null || typeof node !== "object") return;
    if (node.type === "CallExpression") {
      const arg = node.arguments[0];
      const each = families && node.callee.type === "CallExpression"
        && node.callee.callee.type === "MemberExpression" && !node.callee.callee.computed
        && node.callee.callee.property.name === "each"
        && ["test", "it"].includes(node.callee.callee.object.name);
      const name = each ? "test" : node.callee.type === "Identifier" ? node.callee.name : "";
      const title = arg?.type === "StringLiteral" ? arg.value :
        arg?.type === "TemplateLiteral" && !arg.expressions.length ? arg.quasis[0].value.cooked : null;
      if (name === "describe" && title) groups = [...groups,title];
      if (name === "test" || name === "it") {
        if (title) result.push({path, imports, groups, title, body:source.slice(node.start,node.end),
                               ...(families ? {each} : {})});
        return;
      }
    }
    for (const [k,v] of Object.entries(node)) {
      if (!["loc","extra","leadingComments","trailingComments","innerComments"].includes(k)) walk(v,groups);
    }
  }
  walk(tree.program,[]);
}
console.log(JSON.stringify(result));
