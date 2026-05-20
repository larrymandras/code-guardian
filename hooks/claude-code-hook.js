#!/usr/bin/env node
const fs = require("fs");
const path = require("path");
const yaml = require("js-yaml");

const SEVERITY_RANK = { CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1 };
const BLOCK_THRESHOLD = 3; // HIGH and above

function loadRegexRules(rulesDir) {
  const files = fs
    .readdirSync(rulesDir)
    .filter((f) => f.startsWith("cg-") && f.endsWith(".yaml"));
  const rules = [];
  for (const file of files) {
    const content = fs.readFileSync(path.join(rulesDir, file), "utf8");
    const rule = yaml.load(content);
    if (rule.scanner === "regex") {
      rules.push(rule);
    }
  }
  return rules;
}

function extToLanguage(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  const map = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
  };
  return map[ext] || "";
}

function scanContent(content, rules, language) {
  const findings = [];
  if (!language) return findings;
  const lines = content.split("\n");
  for (const rule of rules) {
    if (!rule.languages.includes(language)) continue;
    const flags = rule.pattern.startsWith("(?i)") ? "i" : "";
    const pattern = rule.pattern.replace(/^\(\?i\)/, "");
    const regex = new RegExp(pattern, flags);
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      if (regex.test(line) && !line.includes(`cg-ok: ${rule.id}`)) {
        findings.push({
          ruleId: rule.id,
          severity: rule.severity,
          name: rule.name,
          lineNumber: i + 1,
          lineContent: line.trim(),
          message: rule.message,
          fixHint: rule.fix_hint,
        });
      }
    }
  }
  return findings;
}

function formatOutput(findings) {
  if (findings.length === 0) return null;

  const maxSeverity = Math.max(
    ...findings.map((f) => SEVERITY_RANK[f.severity] || 0)
  );
  const decision = maxSeverity >= BLOCK_THRESHOLD ? "block" : "allow";
  const prefix = decision === "allow" ? "⚠ " : "";

  const messages = findings.map(
    (f) =>
      `${prefix}[${f.ruleId} ${f.severity}] ${f.name}\n` +
      `Line ${f.lineNumber}: ${f.lineContent}\n` +
      `Fix: ${f.fixHint}\n` +
      `Suppress: add '# cg-ok: ${f.ruleId} — reason' to the line`
  );

  return {
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      decision,
      additionalContext: messages.join("\n\n"),
    },
  };
}

let data = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => (data += chunk));
process.stdin.on("end", () => {
  try {
    const input = JSON.parse(data);
    const toolName = input.tool_name || "";
    if (toolName !== "Edit" && toolName !== "Write") return;

    const toolInput = input.tool_input || {};
    const filePath = toolInput.file_path || toolInput.filePath || "";
    const content =
      toolName === "Edit" ? toolInput.new_string || "" : toolInput.content || "";

    if (!content) return;

    const language = extToLanguage(filePath);
    const rulesDir =
      process.env.CODE_GUARDIAN_RULES ||
      path.join(__dirname, "..", "rules");
    const rules = loadRegexRules(rulesDir);
    const findings = scanContent(content, rules, language);
    const output = formatOutput(findings);

    if (output) {
      process.stdout.write(JSON.stringify(output));
    }
  } catch (err) {
    // Silent failure — don't block Claude Code on hook errors
  }
});
