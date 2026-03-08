import time
import subprocess

LOG_FILE = "build.log"

def read_logs():

    with open(LOG_FILE) as f:
        return f.read()


def detect_error(logs):

    if "SyntaxError" in logs:
        return "syntax"

    if "Failed to compile" in logs:
        return "compile"

    return None


def fix_syntax():

    print("Agent fixing syntax error")

    with open("app/src/test.js","w") as f:
        f.write("const a = 1;")


def trigger_build():

    print("Agent triggering rebuild")

    subprocess.run(["python3","ci_runner.py"])


print("Agent started")

logs = read_logs()

error = detect_error(logs)

if error == "syntax":

    fix_syntax()
    trigger_build()