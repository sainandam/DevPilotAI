import subprocess
from utils.logger import get_logger

logger = get_logger(__name__)

KNOWN_PACKAGES = {
    "git": "Git.Git",
    "java": "Oracle.JDK.21",
    "jdk": "Oracle.JDK.21",
    "node": "OpenJS.NodeJS.LTS",
    "nodejs": "OpenJS.NodeJS.LTS",
    "python": "Python.Python.3.12",
    "postman": "Postman.Postman",
    "vscode": "Microsoft.VisualStudioCode",
    "visual studio code": "Microsoft.VisualStudioCode",
    "docker": "Docker.DockerDesktop",
    "mysql": "Oracle.MySQL",
    "postgresql": "PostgreSQL.PostgreSQL",
    "chrome": "Google.Chrome",
    "firefox": "Mozilla.Firefox",
    "7zip": "7zip.7zip",
    "notepad++": "Notepad++.Notepad++",
    "maven": "Apache.Maven",
    "gradle": "Gradle.Gradle",
    "go": "GoLang.Go",
    "golang": "GoLang.Go",
    "rust": "Rustlang.Rust.MSVC",
    "dotnet": "Microsoft.DotNet",
    ".net": "Microsoft.DotNet",
    "azure cli": "Microsoft.AzureCLI",
    "aws cli": "Amazon.AWSCLI",
    "kubectl": "Kubernetes.kubectl",
    "terraform": "HashiCorp.Terraform",
    "ansible": "Ansible.Ansible",
    "vim": "vim.vim",
    "neovim": "Neovim.Neovim",
    "intellij": "JetBrains.Toolbox",
    "pycharm": "JetBrains.PyCharm",
    "webstorm": "JetBrains.WebStorm",
    "android studio": "Google.AndroidStudio",
    "vlc": "VideoLAN.VLC",
    "spotify": "Spotify.Spotify",
    "slack": "Slack.Technologies.Slack",
    "discord": "Discord.Discord",
    "teams": "Microsoft.Teams",
    "zoom": "Zoom.Zoom",
    "thunderbird": "Mozilla.Thunderbird",
    "gimp": "GIMP.GIMP",
    "blender": "BlenderFoundation.Blender",
    "inkscape": "Inkscape.Inkscape",
    "virtualbox": "Oracle.VirtualBox",
    "vmware": "VMware.WorkstationPlayer",
    "putty": "PuTTY.PuTTY",
    "winscp": "WinSCP.WinSCP",
    "filezilla": "FileZilla.FileZilla",
    "sublime": "SublimeHQ.SublimeText",
    "atom": "GitHub.Atom",
    "brave": "Brave.Brave",
    "edge": "Microsoft.Edge",
    "opera": "Opera.Opera",
    "vivaldi": "Vivaldi.Vivaldi",
    "tor": "TorProject.TorBrowser",
    "steam": "Valve.Steam",
    "epic": "EpicGames.EpicGamesLauncher",
    "origin": "ElectronicArts.EAApp",
    "battle": "Blizzard.BattleNet",
    "unity": "UnityTechnologies.UnityHub",
    "unreal": "EpicGames.UnrealEngine",
    "godot": "GodotEngine.Godot",
    "vs": "Microsoft.VisualStudio.2022",
    "visual studio": "Microsoft.VisualStudio.2022",
    "sqlite": "SQLite.SQLite",
    "redis": "Redis.Redis",
    "mongodb": "MongoDB.MongoDB",
    "elasticsearch": "Elastic.Elasticsearch",
    "nginx": "NGINX.NGINX",
    "apache": "Apache.HTTPServer",
    "tomcat": "Apache.Tomcat",
    "jenkins": "Jenkins.Jenkins",
    "gradle": "Gradle.Gradle",
    "clojure": "Clojure.Clojure",
    "scala": "Scala.Scala",
    "haskell": "HaskellPlatform.HaskellPlatform",
    "racket": "Racket.Racket",
    "erlang": "Erlang.ErlangOTP",
    "elixir": "Elixir.Elixir",
    "julia": "Julia.Julia",
    "r": "RProject.R",
    "ruby": "RubyInstallerTeam.Ruby",
    "perl": "StrawberryPerl.StrawberryPerl",
    "php": "PHP.PHP",
    "composer": "Composer.Composer",
    "laragon": "Laragon.Laragon",
    "xampp": "ApacheFriends.XAMPP",
    "wamp": "WampServer.WampServer",
    "mamp": "MAMP.MAMP",
}


def find_chocolatey_package(software_name: str) -> str | None:
    name_lower = software_name.lower().strip()
    choco_packages = {
        "git": "git",
        "java": "openjdk",
        "jdk": "openjdk",
        "node": "nodejs",
        "nodejs": "nodejs",
        "python": "python",
        "postman": "postman",
        "vscode": "vscode",
        "visual studio code": "vscode",
        "docker": "docker-desktop",
        "mysql": "mysql",
        "postgresql": "postgresql",
        "chrome": "googlechrome",
        "firefox": "firefox",
        "7zip": "7zip",
        "notepad++": "notepadplusplus",
        "maven": "maven",
        "gradle": "gradle",
        "go": "golang",
        "golang": "golang",
        "rust": "rust",
        "dotnet": "dotnet",
        ".net": "dotnet",
        "azure cli": "azure-cli",
        "aws cli": "awscli",
        "kubectl": "kubernetes-cli",
        "terraform": "terraform",
        "ansible": "ansible",
        "vim": "vim",
        "neovim": "neovim",
        "intellij": "intellijidea-community",
        "pycharm": "pycharm",
        "webstorm": "webstorm",
        "android studio": "androidstudio",
        "vlc": "vlc",
        "spotify": "spotify",
        "slack": "slack",
        "discord": "discord",
        "teams": "microsoft-teams",
        "zoom": "zoom",
        "thunderbird": "thunderbird",
        "gimp": "gimp",
        "blender": "blender",
        "inkscape": "inkscape",
        "virtualbox": "virtualbox",
        "putty": "putty",
        "winscp": "winscp",
        "filezilla": "filezilla",
        "sublime": "sublimetext3",
        "atom": "atom",
        "brave": "brave",
        "edge": "microsoft-edge",
        "opera": "opera",
        "vivaldi": "vivaldi",
        "steam": "steam",
        "unity": "unity",
        "vs": "visualstudio2022-community",
        "visual studio": "visualstudio2022-community",
        "sqlite": "sqlite",
        "redis": "redis-64",
        "mongodb": "mongodb",
        "nginx": "nginx",
        "apache": "apache-httpd",
        "tomcat": "tomcat",
        "jenkins": "jenkins",
        "php": "php",
        "composer": "composer",
        "xampp": "xampp",
        "ruby": "ruby",
        "perl": "strawberryperl",
    }
    for key, pkg in choco_packages.items():
        if key in name_lower:
            return pkg
    return None


def find_winget_package(software_name: str) -> str | None:
    name_lower = software_name.lower().strip()

    # First check known packages
    for key, package_id in KNOWN_PACKAGES.items():
        if key in name_lower:
            return package_id

    # If not found, search winget
    try:
        result = subprocess.run(
            ["winget", "search", software_name, "--accept-source-agreements"],
            capture_output=True,
            text=True,
            timeout=30,
            encoding='utf-8',
            errors='replace'
        )
        if result.returncode != 0:
            logger.debug("Winget search returned non-zero exit code")
            return None

        lines = result.stdout.splitlines()
        if not lines:
            return None

        # Find column offsets from header line
        header = None
        header_idx = -1
        for idx, line in enumerate(lines):
            if "Name" in line and "Id" in line:
                header = line
                header_idx = idx
                break

        if header is None:
            # Fallback to simple parser
            for line in lines:
                parts = line.split()
                if len(parts) >= 2 and name_lower.split()[0] in line.lower():
                    if "." in parts[1]:
                        return parts[1]
                    return parts[0]
            return None

        id_start = header.find("Id")
        version_start = header.find("Version")

        if id_start == -1 or version_start == -1:
            return None

        for line in lines[header_idx + 1:]:
            if not line.strip() or line.startswith("---") or line.startswith("Name"):
                continue

            pkg_name = line[:id_start].strip()
            pkg_id = line[id_start:version_start].strip()

            if name_lower.split()[0] in pkg_name.lower() or name_lower.split()[0] in pkg_id.lower():
                if pkg_id:
                    logger.info("Found winget package: %s", pkg_id)
                    return pkg_id
    except subprocess.TimeoutExpired:
        logger.error("Winget search timed out")
        return None
    except Exception as exc:
        logger.debug("Winget search failed: %s", exc)

    return None
