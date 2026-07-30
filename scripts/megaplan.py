#!/usr/bin/env python3
"""Unified CLI runner for the Megaplan framework."""
import argparse
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)
for d in (SCRIPT_DIR, PARENT_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)


def main():
    parser = argparse.ArgumentParser(
        prog="megaplan", description="Megaplan plan-tracking CLI runner"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # init
    init_parser = subparsers.add_parser("init", help="Initialize Megaplan in a project")
    init_parser.add_argument(
        "--force", action="store_true", help="Overwrite existing files"
    )
    init_parser.add_argument(
        "--ref", default="", help="Framework git reference tag or branch"
    )
    init_parser.add_argument(
        "--project-dir", default="", help="Target project directory"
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
        "--project-dir", default=".", help="Project root directory"
    )

    # next
    next_parser = subparsers.add_parser(
        "next", help="Find and display the next actionable B-item in the backlog"
    )
    next_parser.add_argument(
        "project_dir", nargs="?", default=".", help="Project directory"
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
        "project_dir", nargs="?", default=".", help="Project directory to verify"
    )
    # review
    review_parser = subparsers.add_parser(
        "review", help="Generate review packet for a B-item"
    )
    review_parser.add_argument(
        "b_item_path", help="Path to B-item detail file"
    )
    review_parser.add_argument(
        "--project-dir", default=".", help="Project root directory"
    )
    review_parser.add_argument(
        "--format", choices=["text", "md"], default="text",
        help="Output format (text or md)",
    )

    # `init` is a thin front for bootstrap.py, which owns the install flags and
    # the messages for the retired ones. Anything this parser does not know is
    # forwarded there, so a retired flag gets bootstrap's explanation instead of
    # a bare `unrecognized arguments` from argparse. Every other subcommand
    # stays strict.
    args, passthrough = parser.parse_known_args()
    if passthrough and args.command != "init":
        parser.error("unrecognized arguments: " + " ".join(passthrough))

    if args.command == "init":
        try:
            import bootstrap
        except ImportError:
            print("Error: bootstrap.py not found.", file=sys.stderr)
            return 1

        target = args.project_dir or os.getcwd()
        argv = ["bootstrap.py", "--project-dir", target]
        if args.force:
            argv.append("--force")
        if args.ref:
            argv.extend(["--ref", args.ref])
        argv.extend(passthrough)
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

    elif args.command == "next":
        import validate_backlog

        return validate_backlog.cmd_next(args.project_dir)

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

    elif args.command == "review":
        import review_packet

        packet, gaps = review_packet.build_review_packet(
            args.b_item_path,
            args.project_dir,
            format_md=(args.format == "md"),
        )
        print(packet)
        return 1 if gaps else 0

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main() or 0)
