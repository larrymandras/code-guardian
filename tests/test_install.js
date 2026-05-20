const { describe, it, beforeEach, afterEach } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { execSync } = require("node:child_process");

const INSTALL_PATH = path.join(__dirname, "..", "hooks", "install.js");

describe("Install Script", () => {
  let tmpDir;
  let settingsPath;

  beforeEach(() => {
    tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "cg-test-"));
    settingsPath = path.join(tmpDir, "settings.json");
  });

  afterEach(() => {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  });

  it("creates settings.json if it does not exist", () => {
    execSync(
      `node "${INSTALL_PATH}" --settings-path "${settingsPath}"`,
      { encoding: "utf8" }
    );
    assert.ok(fs.existsSync(settingsPath));
    const settings = JSON.parse(fs.readFileSync(settingsPath, "utf8"));
    assert.ok(settings.hooks);
    assert.ok(settings.hooks.PreToolUse);
    assert.equal(settings.hooks.PreToolUse.length, 1);
    assert.equal(settings.hooks.PreToolUse[0].matcher, "Write|Edit");
  });

  it("adds hook to existing settings without overwriting", () => {
    fs.writeFileSync(
      settingsPath,
      JSON.stringify({
        hooks: {
          PreToolUse: [
            { matcher: "Read", hooks: [{ type: "command", command: "echo hi" }] },
          ],
        },
      })
    );
    execSync(
      `node "${INSTALL_PATH}" --settings-path "${settingsPath}"`,
      { encoding: "utf8" }
    );
    const settings = JSON.parse(fs.readFileSync(settingsPath, "utf8"));
    assert.equal(settings.hooks.PreToolUse.length, 2);
    assert.equal(settings.hooks.PreToolUse[0].matcher, "Read");
    assert.equal(settings.hooks.PreToolUse[1].matcher, "Write|Edit");
  });

  it("does not duplicate if already installed", () => {
    execSync(
      `node "${INSTALL_PATH}" --settings-path "${settingsPath}"`,
      { encoding: "utf8" }
    );
    execSync(
      `node "${INSTALL_PATH}" --settings-path "${settingsPath}"`,
      { encoding: "utf8" }
    );
    const settings = JSON.parse(fs.readFileSync(settingsPath, "utf8"));
    const cgHooks = settings.hooks.PreToolUse.filter((h) =>
      h.hooks.some((hh) => hh.command.includes("code-guardian"))
    );
    assert.equal(cgHooks.length, 1);
  });
});
