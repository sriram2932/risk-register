"""Command line interface for the risk register.

Usage:

    python -m risk_register init register.json --project "My project" --sample
    python -m risk_register add register.json --title "..." --category Safety --likelihood 3 --impact 4 --owner "A. Tan"
    python -m risk_register list register.json
    python -m risk_register matrix register.json
    python -m risk_register top register.json --n 5
    python -m risk_register report register.json --markdown report.md
    python -m risk_register update register.json R-03 --status mitigating --residual-likelihood 2 --residual-impact 3
    python -m risk_register close register.json R-03
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .matrix import matrix_text
from .model import BAND_ORDER, CATEGORIES, STATUSES, Risk, sort_by_score, top_risks
from .report import list_text, report_markdown, report_text
from .store import RegisterError, find_risk, load_register, next_id, save_register

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_register.json"


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("register", help="path to the register JSON file")
    parser.add_argument(
        "--sample", action="store_true", help="start from the sample register"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="risk_register",
        description="A risk register for a construction project.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="create a new register file")
    init.add_argument("register", help="path to the register JSON file")
    init.add_argument("--project", default="Untitled project")
    init.add_argument(
        "--sample", action="store_true", help="start from the sample register"
    )

    add = sub.add_parser("add", help="add a risk to the register")
    add.add_argument("register", help="path to the register JSON file")
    add.add_argument("--title", required=True)
    add.add_argument("--category", required=True, choices=CATEGORIES)
    add.add_argument("--likelihood", required=True, type=int)
    add.add_argument("--impact", required=True, type=int)
    add.add_argument("--owner", default="Unassigned")
    add.add_argument("--description", default="")
    add.add_argument("--mitigation", default="")
    add.add_argument("--date-raised", default="")
    add.add_argument("--review-date", default="")

    list_cmd = sub.add_parser("list", help="list risks, worst first")
    list_cmd.add_argument("register", help="path to the register JSON file")
    list_cmd.add_argument("--status", choices=STATUSES)
    list_cmd.add_argument("--band", choices=BAND_ORDER)
    list_cmd.add_argument("--category", choices=CATEGORIES)
    list_cmd.add_argument(
        "--all", action="store_true", help="include closed risks (default is active only)"
    )

    update = sub.add_parser("update", help="change a risk")
    update.add_argument("register", help="path to the register JSON file")
    update.add_argument("risk_id", help="risk id, for example R-03")
    update.add_argument("--title")
    update.add_argument("--category", choices=CATEGORIES)
    update.add_argument("--likelihood", type=int)
    update.add_argument("--impact", type=int)
    update.add_argument("--owner")
    update.add_argument("--description")
    update.add_argument("--mitigation")
    update.add_argument("--status", choices=STATUSES)
    update.add_argument("--residual-likelihood", type=int)
    update.add_argument("--residual-impact", type=int)
    update.add_argument("--review-date")

    close = sub.add_parser("close", help="close a risk")
    close.add_argument("register", help="path to the register JSON file")
    close.add_argument("risk_id", help="risk id, for example R-03")

    matrix = sub.add_parser("matrix", help="show the 5 by 5 risk matrix")
    matrix.add_argument("register", help="path to the register JSON file")

    top = sub.add_parser("top", help="show the worst risks")
    top.add_argument("register", help="path to the register JSON file")
    top.add_argument("--n", type=int, default=5)

    report = sub.add_parser("report", help="write a report")
    report.add_argument("register", help="path to the register JSON file")
    report.add_argument("--markdown", help="write a Markdown report to this file")
    report.add_argument("--json", help="write the register as JSON to this file")

    return parser


def _load(path: str) -> dict:
    try:
        return load_register(path)
    except RegisterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


def _save(path: str, project: str, risks: list[Risk]) -> None:
    save_register(path, project, risks)


def cmd_init(args: argparse.Namespace) -> int:
    path = Path(args.register)
    if path.exists():
        print(f"error: {path} already exists", file=sys.stderr)
        return 2
    if args.sample:
        data = _load(str(SAMPLE_PATH))
        save_register(path, data["project"], data["risks"])
        print(f"created {path} from the sample register ({len(data['risks'])} risks)")
    else:
        save_register(path, args.project, [])
        print(f"created empty register {path}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    data = _load(args.register)
    try:
        risk = Risk(
            id=next_id(data["risks"]),
            title=args.title,
            category=args.category,
            likelihood=args.likelihood,
            impact=args.impact,
            owner=args.owner,
            description=args.description,
            mitigation=args.mitigation,
            date_raised=args.date_raised,
            review_date=args.review_date,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    data["risks"].append(risk)
    _save(args.register, data["project"], data["risks"])
    print(f"added {risk.id}: {risk.title} ({risk.score}, {risk.band})")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    data = _load(args.register)
    risks = data["risks"]
    if not args.all:
        risks = [r for r in risks if r.is_active]
    if args.status:
        risks = [r for r in risks if r.status == args.status]
    if args.band:
        risks = [r for r in risks if r.band == args.band]
    if args.category:
        risks = [r for r in risks if r.category == args.category]
    if not risks:
        print("no risks match")
        return 0
    print(list_text(risks), end="")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    data = _load(args.register)
    try:
        risk = find_risk(data["risks"], args.risk_id)
    except RegisterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    changes = {
        "title": args.title,
        "category": args.category,
        "likelihood": args.likelihood,
        "impact": args.impact,
        "owner": args.owner,
        "description": args.description,
        "mitigation": args.mitigation,
        "status": args.status,
        "residual_likelihood": args.residual_likelihood,
        "residual_impact": args.residual_impact,
        "review_date": args.review_date,
    }
    changed = {k: v for k, v in changes.items() if v is not None}
    if not changed:
        print("nothing to change: give at least one option")
        return 2
    for key, value in changed.items():
        setattr(risk, key, value)
    try:
        risk.__post_init__()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    _save(args.register, data["project"], data["risks"])
    print(f"updated {risk.id}: {risk.title} ({risk.score}, {risk.band})")
    return 0


def cmd_close(args: argparse.Namespace) -> int:
    data = _load(args.register)
    try:
        risk = find_risk(data["risks"], args.risk_id)
    except RegisterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    risk.status = "closed"
    _save(args.register, data["project"], data["risks"])
    print(f"closed {risk.id}: {risk.title}")
    return 0


def cmd_matrix(args: argparse.Namespace) -> int:
    data = _load(args.register)
    print(matrix_text(data["risks"]), end="")
    return 0


def cmd_top(args: argparse.Namespace) -> int:
    data = _load(args.register)
    if args.n < 1:
        print("error: --n must be at least 1", file=sys.stderr)
        return 2
    risks = top_risks(data["risks"], args.n)
    if not risks:
        print("no active risks")
        return 0
    print(list_text(risks), end="")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    data = _load(args.register)
    if args.markdown:
        Path(args.markdown).write_text(
            report_markdown(data["project"], data["risks"]), encoding="utf-8"
        )
        print(f"wrote Markdown report to {args.markdown}")
    if args.json:
        payload = {
            "project": data["project"],
            "risks": [r.to_dict() for r in sort_by_score(data["risks"])],
        }
        Path(args.json).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"wrote JSON report to {args.json}")
    if not args.markdown and not args.json:
        print(report_text(data["project"], data["risks"]), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    commands = {
        "init": cmd_init,
        "add": cmd_add,
        "list": cmd_list,
        "update": cmd_update,
        "close": cmd_close,
        "matrix": cmd_matrix,
        "top": cmd_top,
        "report": cmd_report,
    }
    return commands[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
