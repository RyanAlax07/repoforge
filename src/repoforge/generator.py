import re
import subprocess
from pathlib import Path

from .templates import GITIGNORES, LICENSE_TEXT, TEMPLATES


REPOSITORY_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")


def validate_name(name):
    if not REPOSITORY_NAME.fullmatch(name):
        raise ValueError(
            "Repository names must be 1-100 characters and use letters, numbers, "
            "dots, underscores, or hyphens."
        )


def title_for(name):
    return name.replace("-", " ").replace("_", " ").title()


def build_files(name, template, description, license_name):
    title = title_for(name)
    readme = f"""# {title}

{description or "A project created with RepoForge."}

## Getting started

1. Clone the repository.
2. Follow the setup instructions for this project.
3. Run the project locally.

## Development

Add development instructions here.

## Contributing

Contributions are welcome. Please open an issue before making significant changes.

## License

{"This project is licensed under the MIT License." if license_name == "mit" else "License information is available in this repository." if license_name != "none" else "No license is currently specified."}
"""

    files = {
        "README.md": readme,
        ".gitignore": GITIGNORES[template],
        ".github/workflows/ci.yml": """name: CI

on:
  push:
  pull_request:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
""",
    }

    if template in ("python", "cli", "library"):
        files["pyproject.toml"] = f"""[project]
name = "{name}"
version = "0.1.0"
description = "{description or title}"
readme = "README.md"
requires-python = ">=3.9"
"""
        files["src"] = None
        files["tests"] = None
    elif template == "web":
        files["index.html"] = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Project</title>
  </head>
  <body>
    <main>
      <h1>Welcome</h1>
    </main>
  </body>
</html>
"""
        files["styles.css"] = "body {\n  font-family: system-ui, sans-serif;\n  margin: 2rem;\n}\n"
        files["script.js"] = 'console.log("Project ready");\n'

    if license_name in LICENSE_TEXT:
        files["LICENSE"] = LICENSE_TEXT[license_name]
    return files


def write_project(destination, files, force=False):
    destination = destination.resolve()
    if destination.exists() and any(destination.iterdir()) and not force:
        raise FileExistsError(f"Destination is not empty: {destination}")
    destination.mkdir(parents=True, exist_ok=True)

    for relative, content in files.items():
        path = destination / relative
        if content is None:
            path.mkdir(parents=True, exist_ok=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return destination


def run_git(destination, description, github=False, private=True, remote=None):
    commands = [
        ["git", "init", "-b", "main"],
        ["git", "add", "."],
        ["git", "-c", "user.name=RepoForge", "-c", "user.email=repoforge@example.invalid",
         "commit", "-m", "Initial commit"],
    ]
    for command in commands:
        subprocess.run(command, cwd=destination, check=True)

    if github:
        visibility = "--private" if private else "--public"
        command = ["gh", "repo", "create", destination.name, visibility, "--source", str(destination),
                   "--remote", "origin", "--push"]
        if description:
            command.extend(["--description", description])
        subprocess.run(command, check=True)
    elif remote:
        subprocess.run(["git", "remote", "add", "origin", remote], cwd=destination, check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=destination, check=True)
