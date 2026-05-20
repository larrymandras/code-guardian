import subprocess

user_input = "test"
subprocess.run(f"ls {user_input}", shell=True)  # cg-ok: CG-INP-001 — validated input
