const fs = require("fs");
const path = require("path");
const yaml = require("js-yaml");

const rulesDir = path.join(__dirname, "..", "rules");
const ruleFiles = fs
  .readdirSync(rulesDir)
  .filter((f) => f.startsWith("cg-") && f.endsWith(".yaml"))
  .sort();

const entries = ruleFiles.map((file) => {
  const content = fs.readFileSync(path.join(rulesDir, file), "utf8");
  const rule = yaml.load(content);
  return {
    id: rule.id,
    name: rule.name,
    severity: rule.severity,
    category: rule.category,
    scanner: rule.scanner,
    languages: rule.languages,
    file: file,
  };
});

const indexContent = yaml.dump(
  { rules: entries },
  { lineWidth: 120, noRefs: true }
);
fs.writeFileSync(path.join(rulesDir, "index.yaml"), indexContent);
console.log(`Generated index.yaml with ${entries.length} rules`);
