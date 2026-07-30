#!/usr/bin/env python3
"""Unified CLI runner for the Megaplan framework."""
import argparse
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)


def main():
    parser = argparse.ArgumentParser(
        prog="megaplan", description="Megaplan plan-tracking CLI runner"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # init
    init_parser = subparsers.add_parser("init", help="Initialize Megaplan in a project")
    init_parser.add_argument(
        "--with-wiki", action="store_true", help="Include AI wiki templates"
    )
    init_parser.add_argument(
        "--force", action="store_true", help="Overwrite existing files"
    )
    init_parser.add_argument(
        "--ref", default="", help="Framework git reference tag or branch"
    )

    # check
    check_parser = subparsers.add_parser(
        "check", help="Verify workflow gates for a B-item"
    )
    check_parser.add_argument(
        "b_item_path", nargs="?", default="", help="Path to B-item detail file"
    )
    check_parser.add_argument(
        "--run-verifier",
        action="store_true",
        help="Execute test runner and static analysis",
    )
    check_parser.add_argument(
        "--project-dir", default="", help="Project root directory"
    )

    # status
    status_parser = subparsers.add_parser(
        "status", help="Validate backlog integrity and check project status"
    )
    status_parser.add_argument(
        "project_dir", nargs="?", default=".", help="Project directory"
    )
    status_parser.add_argument(
        "--run-verifier",
        action="store_true",
        help="Run verifiers for in-progress items",
    )

    # selftest
    selftest_parser = subparsers.add_parser(
        "selftest", help="Run Megaplan installation self-test"
    )
    selftest_parser.add_argument(
        "--project-dir", default="", help="Project directory to verify"
    )

    args = parser.parse_args()

    if args.command == "init":
        import bootstrap

        argv = ["bootstrap.py", "--project-dir", os.getcwd()]
        if args.with_wiki:
            argv.append("--with-wiki")
        if args.force:
            argv.append("--force")
        if args.ref:
            argv.extend(["--ref", args.ref])
        sys.argv = argv
        return bootstrap.main()

    elif args.command == "check":
        import verify_workflow

        argv = ["verify_workflow.py", "check"]
        if args.b_item_path:
            argv.append(args.b_item_path)
        if args.run_verifier:
            argv.append("--run-verifier")
        if args.project_dir:
            argv.extend(["--project-dir", args.project_dir])
        sys.argv = argv
        return verify_workflow.main()

    elif args.command == "status":
        import validate_backlog

        argv = ["validate_backlog.py", args.project_dir]
        if args.run_verifier:
            argv.append("--run-verifier")
        sys.argv = argv
        return validate_backlog.main()

    elif args.command == "selftest":
        import verify_workflow

        argv = ["verify_workflow.py", "--selftest"]
        if args.project_dir:
            argv.extend(["--project-dir", args.project_dir])
        sys.argv = argv
        return verify_workflow.main()

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main() or 0)
