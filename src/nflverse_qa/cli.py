"""Command line entry point.

    uv run nflverse-qa build          # fetch -> register -> views -> names -> docs
    uv run nflverse-qa build --refresh --tables pbp,schedules
    uv run nflverse-qa validate
    uv run nflverse-qa docs
    uv run nflverse-qa resolve "josh allen" --season 2023
    uv run nflverse-qa sql "SELECT ..."
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import config, docs, exemplars, ingest, names, team_ids, validate, views


def _log(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(asctime)s  %(message)s",
        datefmt="%H:%M:%S",
    )


def cmd_build(args) -> int:
    tables = args.tables.split(",") if args.tables else None
    results = ingest.build(tables=tables, refresh=args.refresh)

    with ingest.connect() as con:
        con.execute("INSTALL json; LOAD json;")
        # The crosswalk and canon_team() macro must exist before views build --
        # several views call the macro.
        n_teams = team_ids.build(con)
        failed_views = views.build(con)
        n_players, n_alias = names.build(con)
        docs.build(con)
        # Exemplars go straight into the prompt, so a broken one teaches the
        # model a pattern that fails. Verify before it can ship.
        ex_results = exemplars.verify_all(con)

    print("\n=== ingest ===")
    for r in results:
        gaps = f"  missing={sorted(r.seasons_failed)}" if r.seasons_failed else ""
        print(f"{r.table:20s} {r.rows:>10,d} rows {r.columns:>4d} cols{gaps}")

    print(f"\n=== names ===\n{n_players:,} players, {n_alias:,} aliases")
    print(f"{n_teams} team codes in crosswalk")

    ex_failed = [r for r in ex_results if not r.passed]
    print(f"{len(ex_results) - len(ex_failed)}/{len(ex_results)} exemplars pass")

    if failed_views:
        print("\n=== VIEW FAILURES ===")
        for f in failed_views:
            print(" ", f)
    if ex_failed:
        print("\n=== EXEMPLAR FAILURES ===")
        for r in ex_failed:
            print(" ", r)

    print(f"\ndb:     {config.DB_PATH}")
    print(f"schema: {config.SCHEMA_DIR}/INDEX.md")
    return 1 if (failed_views or ex_failed) else 0


def cmd_validate(args) -> int:
    with ingest.connect(read_only=True) as con:
        checks = validate.run_all(con, config.LAST_SEASON)
    for c in checks:
        print(c)
    n_failed = sum(1 for c in checks if not c.passed)
    print(f"\n{len(checks) - n_failed}/{len(checks)} passed")
    return 1 if n_failed else 0


def cmd_docs(args) -> int:
    with ingest.connect(read_only=True) as con:
        paths = docs.build(con)
    print(f"wrote {len(paths)} table docs to {config.SCHEMA_DIR}/tables/")
    return 0


def cmd_verify_exemplars(args) -> int:
    with ingest.connect(read_only=True) as con:
        con.execute("LOAD json;")
        results = exemplars.verify_all(con)
    for r in results:
        if not r.passed or args.verbose:
            print(r)
    n_failed = sum(1 for r in results if not r.passed)
    print(f"\n{len(results) - n_failed}/{len(results)} exemplars pass")
    return 1 if n_failed else 0


def cmd_prompt(args) -> int:
    from . import prompt

    with ingest.connect(read_only=True) as con:
        text = prompt.build(con, include_exemplars=not args.no_exemplars)
    if args.out:
        Path(args.out).write_text(text)
        print(f"wrote {len(text):,} chars (~{len(text) // 4:,} tokens) to {args.out}")
    else:
        print(text)
    return 0


def cmd_ask(args) -> int:
    from . import agent, tools

    warehouse = tools.open_warehouse()

    def trace(message) -> None:
        if not args.verbose:
            return
        for block in message.content:
            if block.type == "tool_use":
                arg = block.input.get("query") or block.input.get("name") or ""
                print(f"  [{block.name}] {' '.join(str(arg).split())[:110]}", file=sys.stderr)

    answer = agent.ask(args.question, warehouse=warehouse, on_event=trace)

    print(answer.text)

    if answer.queries:
        print("\n--- queries ---")
        for i, q in enumerate(answer.queries, 1):
            status = "ok" if q.ok else "FAILED"
            print(f"\n[{i}] {status} ({q.row_count} rows, {q.seconds:.2f}s)")
            print("\n".join("    " + line for line in q.sql.strip().splitlines()))
            if q.error:
                print(f"    -> {q.error}")

    # An answer with no successful query was produced from the model's own
    # memory, which is the failure this whole system exists to prevent.
    if not answer.grounded:
        print(
            "\nWARNING: no query succeeded -- this answer is not grounded in the "
            "warehouse and should not be trusted.",
            file=sys.stderr,
        )

    print(
        f"\n[{answer.iterations} turns | in {answer.input_tokens:,} "
        f"(cached {answer.cache_read_tokens:,}) | out {answer.output_tokens:,}]",
        file=sys.stderr,
    )
    return 0 if (answer.grounded and not answer.refused) else 1


def cmd_resolve(args) -> int:
    with ingest.connect(read_only=True) as con:
        hits = names.resolve(con, args.name, position=args.position, season=args.season)
    if not hits:
        print(f"no match for {args.name!r}")
        return 1
    if len(hits) > 1:
        print(f"AMBIGUOUS -- {len(hits)} candidates:")
    for h in hits:
        print(
            f"  {h['gsis_id']}  {h['display_name']:<26} {h['position'] or '??':<3} "
            f"{h['first_season']}-{h['last_season']}  {h['games_played']} g"
        )
    return 0


def cmd_sql(args) -> int:
    with ingest.connect(read_only=True) as con:
        con.execute("LOAD json;")
        print(con.sql(args.query))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nflverse-qa")
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="fetch, register, derive, document")
    p.add_argument("--tables", help="comma-separated subset")
    p.add_argument("--refresh", action="store_true", help="re-download existing seasons")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("validate", help="run integrity checks")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("docs", help="regenerate schema docs")
    p.set_defaults(func=cmd_docs)

    p = sub.add_parser("ask", help="ask a natural-language question")
    p.add_argument("question")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("verify-exemplars", help="execute every prompt exemplar")
    p.set_defaults(func=cmd_verify_exemplars)

    p = sub.add_parser("prompt", help="assemble the text-to-SQL system prompt")
    p.add_argument("--out", help="write to file instead of stdout")
    p.add_argument("--no-exemplars", action="store_true")
    p.set_defaults(func=cmd_prompt)

    p = sub.add_parser("resolve", help="resolve a player name to candidates")
    p.add_argument("name")
    p.add_argument("--position")
    p.add_argument("--season", type=int)
    p.set_defaults(func=cmd_resolve)

    p = sub.add_parser("sql", help="run a read-only query")
    p.add_argument("query")
    p.set_defaults(func=cmd_sql)

    args = parser.parse_args(argv)
    _log(args.verbose or args.command == "build")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
