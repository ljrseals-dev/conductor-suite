"""The `conductor` command."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from .format.game import ConductorGame
from .format.validate import validate
from .graph.queries import playable, provenance_audit
from .provenance.auditor import Auditor
from .provenance.manifest import Manifest
from .provenance.sbom import export_sbom
from .tools import license_linter, prompt_to_stub
from .eval import scorecard


def cmd_validate(args) -> int:
    game = ConductorGame.load(args.game)
    report = validate(game)
    print(json.dumps(report, indent=2))
    return 0 if report["ready_to_ship"] else 1


def cmd_audit(args) -> int:
    auditor = Auditor(Path(args.corpus))
    if args.game:
        report = auditor.audit_game(Path(args.game))
    else:
        raise SystemExit("--game required")
    print(json.dumps(report, indent=2))
    return 0 if report["shippable"] else 1


def cmd_sbom(args) -> int:
    game = ConductorGame.load(args.game)
    sbom = export_sbom(game.provenance, Path(args.out))
    print(f"wrote {args.out} ({len(sbom['components'])} components)")
    return 0


def cmd_synth(args) -> int:
    game = prompt_to_stub(args.prompt, seed=args.seed)
    game.save(args.out)
    print(f"synthesized {args.out}")
    return 0


def cmd_eval(args) -> int:
    game = ConductorGame.load(args.game)
    card = scorecard.build(game,
                           world_model_path=args.world_model,
                           human_review=None)
    scorecard.save(card, Path(args.out))
    print(json.dumps(card, indent=2))
    return 0 if card["shipped"] else 1


def cmd_lint(args) -> int:
    ok, issues = license_linter.lint(Path(args.checkpoint_dir),
                                     Path(args.corpus))
    print(json.dumps({"ok": ok, "issues": issues}, indent=2))
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="conductor")
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate")
    v.add_argument("game")
    v.set_defaults(fn=cmd_validate)

    a = sub.add_parser("audit")
    a.add_argument("--corpus", required=True)
    a.add_argument("--game", required=True)
    a.set_defaults(fn=cmd_audit)

    s = sub.add_parser("sbom")
    s.add_argument("--game", required=True)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_sbom)

    sy = sub.add_parser("synth")
    sy.add_argument("prompt")
    sy.add_argument("--out", required=True)
    sy.add_argument("--seed", type=int, default=0)
    sy.set_defaults(fn=cmd_synth)

    e = sub.add_parser("eval")
    e.add_argument("--game", required=True)
    e.add_argument("--world-model", default=None)
    e.add_argument("--out", required=True)
    e.set_defaults(fn=cmd_eval)

    l = sub.add_parser("lint")
    l.add_argument("--checkpoint-dir", required=True)
    l.add_argument("--corpus", required=True)
    l.set_defaults(fn=cmd_lint)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
