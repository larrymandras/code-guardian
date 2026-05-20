import subprocess
import os

user_input = "test"
subprocess.run(["ls", user_input])
os.system("echo hello")
subprocess.run("ls -la", shell=True)
