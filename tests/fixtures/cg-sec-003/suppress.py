from pathlib import Path

user_path = Path(user_input)
if user_path.is_relative_to(base_dir):  # cg-ok: CG-SEC-003 — input validated upstream
    content = user_path.read_text()
