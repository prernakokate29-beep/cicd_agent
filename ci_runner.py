import subprocess

def run_build():

    with open("build.log", "w") as log:

        process = subprocess.run(
            ["npm","run","build"],
            cwd="app",
            stdout=log,
            stderr=log
        )

    return process.returncode


print("Starting CI build...")

status = run_build()

if status == 0:

    print("Build successful")

else:

    print("Build failed. Starting agent")

    subprocess.run(["python3","agent/agent.py"])