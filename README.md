# RepoForge

RepoForge creates polished local and GitHub repositories with a complete project
structure, license, ignore rules, documentation, and Git history.

## Features

- Python, CLI, web, library, and documentation templates
- MIT, Apache 2.0, GPL 3.0, and no-license options
- Git initialization, first commit, and optional remote push
- GitHub repository creation through the `gh` CLI
- Safe overwrite protection and dry-run mode
- Professional default files and generated project metadata

## Installation

```bash
python3 -m pip install .
repo-forge --help
```

## Create a project

```bash
repo-forge new my-api \
  --template python \
  --description "A fast and friendly API" \
  --license mit \
  --github \
  --public
```

Preview a project without writing files:

```bash
repo-forge new my-api --template cli --dry-run
```

List available templates and licenses:

```bash
repo-forge templates
repo-forge licenses
```
