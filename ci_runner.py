import subprocess
import sys

def run_build():

    print("Starting CI build...")

    process = subprocess.Popen(
        ["npm", "run", "build"],
        cwd="app",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    with open("build.log", "w") as log_file:
        for line in process.stdout:
            print(line, end="")      # show logs live
            log_file.write(line)    # also save logs

    process.wait()

    return process.returncode


if __name__ == "__main__":

    status = run_build()

    if status != 0:

        print("Build failed")

        subprocess.run([sys.executable, "agent/agent.py"])

    else:

        print("Build successful")