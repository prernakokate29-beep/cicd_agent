import subprocess
import time

last_commit = None

while True:

    commit = subprocess.check_output(
        ["git","rev-parse","HEAD"]
    ).decode().strip()

    if commit != last_commit:

        print("New commit detected")

        subprocess.run(["python3","ci_runner.py"])

        last_commit = commit

    time.sleep(5)