"""Command line entry point.

    uv run coaches-booth                # open the page; the first run sets up the data
    uv run coaches-booth build          # fetch -> register -> views -> names -> docs
    uv run coaches-booth refresh        # re-download the current season, then build
    uv run coaches-booth build --refresh --tables pbp,schedules
    uv run coaches-booth validate
    uv run coaches-booth docs
    uv run coaches-booth resolve "josh allen" --season 2023
    uv run coaches-booth sql "SELECT ..."
"""

from __future__ import annotations

import argparse
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

from . import config, coverage, docs, exemplars, ingest, metrics, names, validate, warehouse


def _log(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(asctime)s  %(message)s",
        datefmt="%H:%M:%S",
    )


def _print_report(report: warehouse.BuildReport) -> int:
    for r in report.feeds:
        print(f"{r.table:20s} {r.rows:>10,d} rows {r.columns:>4d} cols")
    for w in report.warnings:
        print(f"warning: {w}")
    for f in report.failures:
        print(f"FAILED:  {f}")
    print(f"\n{report.passed} checks passed, {len(report.failures)} failed, "
          f"{len(report.warnings)} warnings")
    print(report.summary)
    if report.published:
        print(f"published {config.DB_PATH}")
    else:
        print(f"NOT published; the live warehouse is unchanged. Rejected build: "
              f"{config.DB_PATH.with_suffix('.rejected.duckdb')}")
    return 0 if report.published else 1


def cmd_build(args) -> int:
    tables = args.tables.split(",") if args.tables else None
    return _print_report(
        warehouse.build(tables=tables, refresh_all=args.refresh, fetch=not args.no_fetch)
    )


def cmd_refresh(args) -> int:
    return _print_report(warehouse.build(refresh_current=True))


def cmd_validate(args) -> int:
    with ingest.connect(read_only=True) as con:
        checks = validate.run_all(con, config.LAST_SEASON)
    for c in checks:
        print(c)
    n_failed = sum(1 for c in checks if not c.passed)
    n_blocking = sum(1 for c in checks if not c.passed and c.blocking)
    print(f"\n{len(checks) - n_failed}/{len(checks)} passed")
    return 1 if n_blocking else 0


def cmd_coverage(args) -> int:
    with ingest.connect(read_only=True) as con:
        print(coverage.render(coverage.sort_columns(coverage.columns(con))))
    return 0


def cmd_docs(args) -> int:
    with ingest.connect(read_only=True) as con:
        paths = docs.build(con)
    print(f"wrote {len(paths)} table docs to {config.REFERENCE_DIR}/tables/")
    return 0


def cmd_verify_exemplars(args) -> int:
    with ingest.connect(read_only=True) as con:
        con.execute("LOAD json;")
        results = exemplars.verify_all(con) + metrics.verify_all(con)
    for r in results:
        if not r.passed or args.verbose:
            print(r)
    n_failed = sum(1 for r in results if not r.passed)
    print(f"\n{len(results) - n_failed}/{len(results)} exemplars and metrics pass")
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


def cmd_connect(args) -> int:
    """Give Claude Code the tools, so NFL questions work there too."""
    server = Path(sys.executable).with_name("coaches-booth-mcp")
    if not shutil.which("claude"):
        print("Claude Code isn't installed. Get it at https://claude.com/claude-code, "
              "then run this again.", file=sys.stderr)
        return 1
    subprocess.run(["claude", "mcp", "remove", "nfl-stats", "-s", "user"], capture_output=True)
    done = subprocess.run(["claude", "mcp", "add", "--scope", "user", "nfl-stats", "--", str(server)],
                          capture_output=True, text=True)
    if done.returncode:
        print(done.stderr.strip() or done.stdout.strip(), file=sys.stderr)
        return 1
    print("Claude Code can now answer NFL questions in any new session.\n\n"
          "For the Claude desktop app, add this under Settings > Developer > Edit Config:\n")
    print(json.dumps({"mcpServers": {"nfl-stats": {"command": str(server)}}}, indent=2))
    return 0


def cmd_export_site(args) -> int:
    from . import site

    files = site.export(Path(args.out))
    size = sum(f.stat().st_size for f in files) / 1e6
    print(f"wrote {len(files)} files, {size:.1f} MB, to {args.out}")
    return 0


def cmd_ui(args) -> int:
    from . import web

    return web.serve(args.port, open_browser=not args.no_open)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="coaches-booth")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.set_defaults(func=cmd_ui, port=8770, no_open=False)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("build", help="fetch, register, derive, document")
    p.add_argument("--tables", help="comma-separated subset")
    p.add_argument("--refresh", action="store_true", help="re-download existing seasons")
    p.add_argument("--no-fetch", action="store_true", help="rebuild from Parquet on disk")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("refresh", help="re-download the current season and rebuild (daily job)")
    p.set_defaults(func=cmd_refresh)

    p = sub.add_parser("validate", help="run integrity checks")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("coverage", help="show what became of every column in the data")
    p.set_defaults(func=cmd_coverage)

    p = sub.add_parser("docs", help="regenerate schema docs")
    p.set_defaults(func=cmd_docs)

    p = sub.add_parser("ask", help="ask a natural-language question")
    p.add_argument("question")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("ui", help="open a local web page for asking questions")
    p.add_argument("--port", type=int, default=8770)
    p.add_argument("--no-open", action="store_true", help="don't open the browser")
    p.set_defaults(func=cmd_ui)

    p = sub.add_parser("connect", help="add the NFL tools to Claude Code")
    p.set_defaults(func=cmd_connect)

    p = sub.add_parser("export-site", help="write the live version as static files")
    p.add_argument("out", nargs="?", default="_site")
    p.set_defaults(func=cmd_export_site)

    p = sub.add_parser("verify-exemplars", help="execute every prompt exemplar and metric")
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
    _log(args.verbose or args.command in ("build", "refresh"))
    if args.command not in (None, "ui", "connect", "build", "refresh") and not config.DB_PATH.exists():
        print(f"No database at {config.DB_PATH}. Run `coaches-booth build` first.",
              file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
