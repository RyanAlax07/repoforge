import argparse
import sys
from pathlib import Path

from .generator import build_files, run_git, validate_name, write_project
from .templates import LICENSES, TEMPLATES


def add_new_parser(subparsers):
    parser = subparsers.add_parser("new", help="create a new repository")
    parser.add_argument("name", help="repository directory and name")
    parser.add_argument("--template", choices=TEMPLATES, default="python")
    parser.add_argument("--description", default="")
    parser.add_argument("--license", dest="license_name", choices=LICENSES, default="mit")
    parser.add_argument("--directory", default=".", help="parent directory")
    parser.add_argument("--github", action="store_true", help="create and push a GitHub repository")
    parser.add_argument("--public", action="store_true", help="make a GitHub repository public")
    parser.add_argument("--remote", help="add and push to an existing Git remote")
    parser.add_argument("--force", action="store_true", help="allow writing into a non-empty directory")
    parser.add_argument("--dry-run", action="store_true", help="preview files without writing")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="repo-forge",
        description="Create polished local and GitHub repositories.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    add_new_parser(subparsers)

    subparsers.add_parser("templates", help="list available project templates")
    subparsers.add_parser("licenses", help="list available licenses")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "templates":
        for name, description in TEMPLATES.items():
            print(f"{name:10} {description}")
        return 0

    if args.command == "licenses":
        for name in LICENSES:
            print(name)
        return 0

    try:
        validate_name(args.name)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    destination = Path(args.directory) / args.name
    files = build_files(args.name, args.template, args.description, args.license_name)

    if args.dry_run:
        print(f"Would create {destination}")
        for path in files:
            print(f"  {path}")
        print("  git init")
        print("  initial commit")
        if args.github:
            print("  create GitHub repository and push")
        return 0

    try:
        write_project(destination, files, force=args.force)
    except FileExistsError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    try:
        run_git(
            destination,
            args.description,
            github=args.github,
            private=not args.public,
            remote=args.remote,
        )
    except FileNotFoundError as error:
        print(f"Error: required command not found: {error.filename}", file=sys.stderr)
        return 127
    except Exception as error:
        print(f"Error: repository setup failed: {error}", file=sys.stderr)
        return 1

    print(f"Created {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
