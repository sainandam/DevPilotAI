import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL, PROMPTS_DIR
from planner.schema import CommandResult, PhaseStep, RecoveryAction
from utils.logger import get_logger

load_dotenv()
logger = get_logger(__name__)


class AISolver:
    def suggest_recovery(self, step: PhaseStep, failed_result: CommandResult) -> RecoveryAction:
        if not GEMINI_API_KEY:
            return RecoveryAction(strategy="none", reason="No API key for AI recovery")

        try:
            with open(PROMPTS_DIR / "recovery_prompt.txt", "r", encoding="utf-8") as f:
                system_prompt = f.read()

            prompt = f"""{system_prompt}

Failed Step: {step.name}
Tool: {step.tool}
Command: {step.command}
Error: {failed_result.stderr}
Stdout: {failed_result.stdout[:300]}

Return a JSON object with: strategy, command (recovery command or null), reason
"""
            client = genai.Client(api_key=GEMINI_API_KEY)
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=RecoveryAction,
                    temperature=0.3,
                ),
            )
            return response.parsed or RecoveryAction(strategy="none", reason="AI returned empty")
        except Exception as exc:
            logger.error("AI recovery failed: %s", exc)
            return RecoveryAction(strategy="none", reason=str(exc))
