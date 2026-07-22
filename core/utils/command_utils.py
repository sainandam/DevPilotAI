import re


def sanitize_command(command: str) -> str:
    return command.strip()


def is_destructive_command(command: str) -> bool:
    patterns = [
        r"Remove-Item\s+-Recurse",
        r"rm\s+-rf",
        r"format\s+[a-z]:",
        r"del\s+/f",
    ]
    return any(re.search(p, command, re.IGNORECASE) for p in patterns)
