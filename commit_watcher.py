import subprocess
import time
import sys

last_commit = None

while True:
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    except subprocess.CalledProcessError:
        commit = None

    if commit != last_commit:
        print("New commit detected")
        # Launch ci_runner.py with the same Python interpreter to avoid multiple Python versions
        subprocess.run([sys.executable, "ci_runner.py"])
        last_commit = commit

    time.sleep(5)