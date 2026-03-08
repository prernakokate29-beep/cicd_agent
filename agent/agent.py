import subprocess
import sys
import os
import re
import shutil

# -------------------------
# GitPython
# -------------------------
try:
    from git import Repo
except ImportError:
    print("GitPython missing. Install with:")
    print(f"{sys.executable} -m pip install GitPython")
    sys.exit(1)

# -------------------------
# Check git binary
# -------------------------
if shutil.which("git") is None:
    print("Warning: git executable not found on PATH")

# -------------------------
# LangChain / Gemini
# -------------------------
LLM_AVAILABLE = True

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain.schema import HumanMessage
except Exception:
    LLM_AVAILABLE = False
    print("LangChain Gemini not installed.")
    print(f"Install with: {sys.executable} -m pip install langchain langchain-google-genai")

LOG_FILE = "build.log"

# -------------------------
# Gemini API key
# -------------------------
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("GEMINI_API_KEY not set — running without AI fix")
    LLM_AVAILABLE = False
else:
    os.environ["GOOGLE_API_KEY"] = api_key

# -------------------------
# Initialize LLM
# -------------------------
llm = None

if LLM_AVAILABLE:
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash-latest",
            temperature=0
        )
    except Exception as e:
        print("Failed to initialize Gemini:", e)
        LLM_AVAILABLE = False

# -------------------------
# Read logs
# -------------------------
def read_logs():

    if not os.path.exists(LOG_FILE):
        print("build.log not found")
        sys.exit()

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return f.read()

# -------------------------
# Detect failing file
# -------------------------
def detect_file(logs):

    match = re.search(r"src\/[^\s]+\.js", logs)

    if match:
        return os.path.join("app", match.group(0))

    return None

# -------------------------
# Read file code
# -------------------------
def read_code(file_path):

    if not os.path.exists(file_path):
        print("File not found:", file_path)
        sys.exit()

    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

# -------------------------
# Ask AI for fix
# -------------------------
def ask_ai_to_fix(code, logs):

    prompt = f"""
You are a senior React developer.

The following React project failed during CI build.

ERROR LOG:
{logs}

FILE CODE:
{code}

Fix the error.

Return ONLY the corrected code.
Do not explain anything.
"""

    if not LLM_AVAILABLE or llm is None:
        print("LLM unavailable — returning original code")
        return code

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        return response.content
    except Exception as e:
        print("AI request failed:", e)
        return code

# -------------------------
# Apply fix
# -------------------------
def apply_fix(file_path, fixed_code):

    print("Applying AI fix to:", file_path)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(fixed_code)

# -------------------------
# Commit fix
# -------------------------
def commit_fix():

    print("Committing fix to git...")

    try:
        repo = Repo(".")

        repo.git.add(A=True)

        repo.index.commit("AI Agent Auto Fix")

        try:
            repo.remote(name="origin").push()
        except:
            print("Push skipped (no remote)")
    except Exception as e:
        print("Git commit failed:", e)

# -------------------------
# Trigger rebuild
# -------------------------
def trigger_build():

    print("Triggering rebuild...")

    subprocess.run([sys.executable, "ci_runner.py"])

# -------------------------
# Deploy app
# -------------------------
def deploy_app():

    print("Deploying application...")

    subprocess.run(["docker", "build", "-t", "react-ai-app", "."])

    subprocess.run([
        "docker", "run",
        "-d",
        "--rm",
        "-p", "3000:3000",
        "react-ai-app"
    ])

# -------------------------
# MAIN
# -------------------------
def main():

    print("AI Agent started")

    logs = read_logs()

    file_path = detect_file(logs)

    if not file_path:
        print("Could not detect failing file from logs")
        sys.exit()

    print("Failing file detected:", file_path)

    code = read_code(file_path)

    fixed_code = ask_ai_to_fix(code, logs)

    apply_fix(file_path, fixed_code)

    commit_fix()

    trigger_build()

    deploy_app()

# -------------------------
# Run
# -------------------------
if __name__ == "__main__":
    main()