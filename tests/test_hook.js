const { describe, it } = require("node:test");
const assert = require("node:assert/strict");
const { execSync } = require("node:child_process");
const path = require("node:path");

const HOOK_PATH = path.join(__dirname, "..", "hooks", "claude-code-hook.js");

function runHook(input) {
  try {
    const result = execSync(`node "${HOOK_PATH}"`, {
      input: JSON.stringify(input),
      encoding: "utf8",
      timeout: 5000,
    });
    return result.trim() ? JSON.parse(result.trim()) : null;
  } catch (err) {
    if (err.stdout && err.stdout.trim()) {
      return JSON.parse(err.stdout.trim());
    }
    return null;
  }
}

describe("Claude Code Hook", () => {
  it("blocks Edit with HIGH severity violation", () => {
    const result = runHook({
      tool_name: "Edit",
      tool_input: {
        file_path: "/project/api.py",
        old_string: "placeholder",
        new_string: 'result = client.execute(query=f"slug=eq.{slug}")',
      },
    });
    assert.ok(result, "Hook should return output");
    assert.equal(result.hookSpecificOutput.decision, "block");
    assert.ok(result.hookSpecificOutput.additionalContext.includes("CG-SEC-002"));
  });

  it("blocks Write with CRITICAL severity violation", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/server.py",
        content: 'app = CORSMiddleware(app, allow_origins=["*"])',
      },
    });
    assert.ok(result, "Hook should return output");
    assert.equal(result.hookSpecificOutput.decision, "block");
    assert.ok(result.hookSpecificOutput.additionalContext.includes("CG-SEC-004"));
  });

  it("allows with warning for MEDIUM severity violation", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/handler.py",
        content: "data = await request.read()",
      },
    });
    assert.ok(result, "Hook should return output");
    assert.equal(result.hookSpecificOutput.decision, "allow");
    assert.ok(result.hookSpecificOutput.additionalContext.includes("CG-RES-002"));
  });

  it("returns nothing for clean code", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/clean.py",
        content: "x = 1 + 2\nprint(x)",
      },
    });
    assert.equal(result, null);
  });

  it("respects suppression comments", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/api.py",
        content:
          'result = client.execute(query=f"slug=eq.{slug}")  # cg-ok: CG-SEC-002 — validated',
      },
    });
    assert.equal(result, null);
  });

  it("skips rules that do not match file language", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/styles.css",
        content: 'query = f"test"',
      },
    });
    assert.equal(result, null);
  });

  it("handles non-Edit/Write tools gracefully", () => {
    const result = runHook({
      tool_name: "Read",
      tool_input: { file_path: "/project/api.py" },
    });
    assert.equal(result, null);
  });

  it("reports multiple violations in one output", () => {
    const result = runHook({
      tool_name: "Write",
      tool_input: {
        file_path: "/project/bad.py",
        content:
          'query=f"slug=eq.{slug}"\ndata = request.read()\npath = file.filename',
      },
    });
    assert.ok(result, "Hook should return output");
    assert.equal(result.hookSpecificOutput.decision, "block");
    const ctx = result.hookSpecificOutput.additionalContext;
    assert.ok(ctx.includes("CG-SEC-002"));
    assert.ok(ctx.includes("CG-RES-002"));
    assert.ok(ctx.includes("CG-SEC-006"));
  });
});
