import os
import json
import urllib.request
from dotenv import load_dotenv
from google import genai
from google.genai import types
from planner.schema import Workflow
from utils.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

# Load configurations
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")

OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def parse_workflow_json(json_text: str) -> Workflow:
    """Parse JSON text into a Workflow object, cleaning markdown tags if necessary."""
    json_text = json_text.strip()
    if json_text.startswith("```"):
        # Remove code block formatting
        lines = json_text.splitlines()
        if lines[0].startswith("```json") or lines[0].startswith("```"):
            lines = lines[1:]
        if lines[-1].startswith("```"):
            lines = lines[:-1]
        json_text = "\n".join(lines).strip()
        
    try:
        # Pydantic v2 compatible
        return Workflow.model_validate_json(json_text)
    except AttributeError:
        # Pydantic v1 compatible fallback
        return Workflow.parse_raw(json_text)


def query_openai_compatible(api_base: str, api_key: str, model: str, system_prompt: str, user_prompt: str) -> str:
    """Query an OpenAI-compatible API using standard urllib."""
    url = f"{api_base.rstrip('/')}/chat/completions"
    headers = {
        "Content-Type": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
        
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            return res_data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.error(f"Error querying OpenAI-compatible endpoint ({url}): {e}")
        raise e


def query_gemini(system_prompt: str, user_prompt: str) -> str:
    """Query Gemini using the google-genai SDK."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set.")
        
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # We combine system prompt and user prompt for safety or pass them via config
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=Workflow,
            temperature=0.2,
        ),
    )
    return response.text


def generate_workflow_from_llm(user_input: str, is_recovery: bool = False, recovery_context: str = "") -> Workflow:
    """
    Generate or update a Workflow based on user_input.
    If is_recovery is True, it will generate an updated workflow based on recovery_context.
    """
    import shutil
    choco_installed = shutil.which("choco") is not None
    winget_installed = shutil.which("winget") is not None

    system_context = (
        f"\nLOCAL MACHINE ENVIRONMENT:\n"
        f"- Chocolatey (choco): {'INSTALLED (Preferred, use this for packages)' if choco_installed else 'NOT INSTALLED'}\n"
        f"- Windows Package Manager (winget): {'INSTALLED' if winget_installed else 'NOT INSTALLED (Do not plan winget commands)'}\n"
    )

    system_prompt = (
        "You are DevPilot AI Workflow Planner - an expert in Windows desktop automation and software engineering.\n"
        "You create structured multi-phase workflows for Windows desktop automation.\n"
        "You NEVER execute commands — you only plan them.\n\n"
        f"{system_context}\n"
        "Allowed tools: winget, powershell, cmd, verify, manual\n\n"
        "COMMAND BEST PRACTICES:\n"
        "- Winget: Always use --accept-package-agreements --accept-source-agreements for automation\n"
        "- Chocolatey: Always use choco install <pkg> -y for non-interactive installation\n"
        "- PowerShell: Use -ErrorAction Stop for critical commands, try-catch for optional ones\n"
        "- Verification: Use specific version checks (git --version, java -version, etc.)\n"
        "- Environment: Check PATH and specific env vars (JAVA_HOME, NODE_PATH, etc.)\n\n"
        "You MUST return a JSON object conforming exactly to the following structure:\n"
        "{\n"
        "  \"goal\": \"A description of the overall goal (e.g. Install Git)\",\n"
        "  \"estimated_time\": \"Estimated duration, e.g. 5 minutes\",\n"
        "  \"rollback_plan\": \"Command to rollback/uninstall changes\",\n"
        "  \"phases\": [\n"
        "    {\n"
        "      \"phase_number\": 1,\n"
        "      \"name\": \"Phase Name\",\n"
        "      \"description\": \"Description of what this phase does\",\n"
        "      \"steps\": [\n"
        "        {\n"
        "          \"name\": \"Step Name\",\n"
        "          \"tool\": \"powershell\", // must be: powershell, cmd, winget, chocolatey, verify, or manual\n"
        "          \"command\": \"exact command to run (null for manual steps)\",\n"
        "          \"action\": \"what this step does\",\n"
        "          \"reason\": \"why this step is needed\",\n"
        "          \"confidence\": 90\n"
        "        }\n"
        "      ]\n"
        "    }\n"
        "  ]\n"
        "}"
    )

    if is_recovery:
        user_prompt = (
            f"The execution of the workflow encountered an error.\n"
            f"Please generate an updated/recovery workflow to complete the goal.\n"
            f"Goal: {user_input}\n"
            f"Recovery Context:\n{recovery_context}\n\n"
            f"Do not include steps that have already successfully run and do not need to be run again, unless they need to be repeated.\n"
            f"Give the process or steps of: \"{user_input}\""
        )
    else:
        user_prompt = f"Give the process or steps of: \"{user_input}\""

    # Attempt OpenAI first, then Ollama (if configured/available), then Gemini
    if OPENAI_API_KEY:
        try:
            logger.info("Using OpenAI client...")
            response_text = query_openai_compatible(
                api_base=OPENAI_API_BASE,
                api_key=OPENAI_API_KEY,
                model=OPENAI_MODEL,
                system_prompt=system_prompt,
                user_prompt=user_prompt
            )
            return parse_workflow_json(response_text)
        except Exception as e:
            logger.warning(f"OpenAI workflow generation failed: {e}. Falling back to Gemini.")

    # Try local Ollama if configured
    if os.getenv("USE_OLLAMA") == "true":
        try:
            logger.info("Using Ollama client...")
            response_text = query_openai_compatible(
                api_base=OLLAMA_API_BASE,
                api_key="",
                model=OLLAMA_MODEL,
                system_prompt=system_prompt,
                user_prompt=user_prompt
            )
            return parse_workflow_json(response_text)
        except Exception as e:
            logger.warning(f"Ollama workflow generation failed: {e}. Falling back to Gemini.")

    # Default to Gemini
    logger.info("Using Gemini client...")
    try:
        response_text = query_gemini(system_prompt, user_prompt)
        return parse_workflow_json(response_text)
    except Exception as e:
        logger.error(f"Gemini workflow generation failed: {e}")
        raise e
