#!/usr/bin/env node
const fs = require("fs");
const path = require("path");
const os = require("os");

const args = process.argv.slice(2);
const isGlobal = args.includes("--global");

let settingsPath;
const settingsOverride = args.find((a) => a.startsWith("--settings-path"));
if (settingsOverride) {
  const idx = args.indexOf(settingsOverride);
  settingsPath =
    settingsOverride.includes("=")
      ? settingsOverride.split("=")[1]
      : args[idx + 1];
} else if (isGlobal) {
  settingsPath = path.join(os.homedir(), ".claude", "settings.json");
} else {
  settingsPath = path.join(process.cwd(), ".claude", "settings.json");
}

const hookCommand = `node "${path
  .join(__dirname, "claude-code-hook.js")
  .replace(/\\/g, "/")}"`;

const hookEntry = {
  matcher: "Write|Edit",
  hooks: [
    {
      type: "command",
      command: hookCommand,
      timeout: 10,
    },
  ],
};

let settings = {};
if (fs.existsSync(settingsPath)) {
  settings = JSON.parse(fs.readFileSync(settingsPath, "utf8"));
}

if (!settings.hooks) settings.hooks = {};
if (!settings.hooks.PreToolUse) settings.hooks.PreToolUse = [];

const alreadyInstalled = settings.hooks.PreToolUse.some((entry) =>
  entry.hooks?.some((h) => h.command?.includes("code-guardian"))
);

if (alreadyInstalled) {
  console.log("Code Guardian hook already installed in", settingsPath);
  process.exit(0);
}

settings.hooks.PreToolUse.push(hookEntry);

const dir = path.dirname(settingsPath);
if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });

fs.writeFileSync(settingsPath, JSON.stringify(settings, null, 2) + "\n");
console.log(
  `Code Guardian hook installed ${isGlobal ? "globally" : "for project"} in ${settingsPath}`
);
