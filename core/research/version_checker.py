VERSION_HINTS = {
    "java": "21",
    "node": "LTS",
    "nodejs": "LTS",
    "python": "3.12",
    "git": "latest",
    "postman": "latest",
    "docker": "latest",
}


def get_latest_version_hint(software_name: str) -> str | None:
    name_lower = software_name.lower()
    for key, version in VERSION_HINTS.items():
        if key in name_lower:
            return version
    return "latest"
