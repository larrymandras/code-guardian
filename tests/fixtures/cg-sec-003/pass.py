from pathlib import Path

user_path = Path(user_input).resolve()
if user_path.is_relative_to(base_dir):
    content = user_path.read_text()
