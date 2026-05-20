import subprocess
import os

user_input = "test"
subprocess.run(f"ls {user_input}", shell=True)
os.system(f"echo {user_input}")
