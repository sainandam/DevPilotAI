import re
import shutil
import subprocess


def extract_software_name(request: str) -> str:
    request_lower = request.lower()

    # Check for known software names first to avoid generic extraction failure
    known_software = {
        "java": "Java",
        "jdk": "Java",
        "node": "Node.js",
        "nodejs": "Node.js",
        "git": "Git",
        "python": "Python",
        "postman": "Postman",
        "docker": "Docker",
        "vscode": "VS Code",
        "visual studio code": "VS Code",
        "mysql": "MySQL",
        "postgresql": "PostgreSQL",
        "chrome": "Google Chrome",
        "firefox": "Firefox",
        "notepad++": "Notepad++",
    }

    for key, name in known_software.items():
        if key in request_lower:
            return name

    patterns = [
        r"install\s+(.+?)(?:\s+on|\s+for|\s*$)",
        r"setup\s+(.+?)(?:\s+environment|\s*$)",
        r"configure\s+(.+?)(?:\s*$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, request, re.IGNORECASE)
        if match:
            extracted = match.group(1).strip().rstrip(".")
            # Clean up common generic words
            words_to_remove = ["a", "an", "the", "complete", "latest", "stable", "version", "of"]
            extracted_words = extracted.split()
            cleaned_words = [w for w in extracted_words if w.lower() not in words_to_remove]
            return " ".join(cleaned_words)

    return request.strip()


def detect_installed_software(request: str) -> list[str]:
    name = extract_software_name(request)
    found = []
    commands = [
        ["winget", "list", "--query", name],
        ["where", name.split()[0].lower()],
    ]
    for cmd in commands:
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if result.returncode == 0 and name.lower() in result.stdout.lower():
                found.append(name)
                break
        except Exception:
            continue

    for binary in [name.split()[0].lower(), "java", "git", "node", "python"]:
        if shutil.which(binary):
            label = binary.capitalize()
            if label not in found and binary in request.lower():
                found.append(label)
    return found
