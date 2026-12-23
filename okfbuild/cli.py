"""Command-line entry point (`greek-knowledge`, see pyproject.toml's
[project.scripts]) for this KB's sources -- lookup, build, query and cllg
are read-only exploration (a lookup can add source answers to the
data/*-cache/ folders). regenerate is the one subcommand that generates
this repo's tracked words/ content, and only with an explicit --write
flag (see _cmd_regenerate's docstring for why that matters); check
validates any committed concept file (words/, grammar/, culture/, texts/)
instead of generating it, and only writes with an explicit --fix flag
(see okfbuild/check.py); verify changes nothing but the `verified:` record
of the concept files it is given (see check.record_verification). No other
command in this codebase writes there -- in
particular, the test suite doesn't: tests/test_pilot_acceptance.py
validates a real pipeline.run() against a scratch directory, never the
real repo root, so `uv run pytest` (with or without -m flags) can never
change tracked content as a side effect.
"""

import argparse
import os
import sys
from pathlib import Path

from okfbuild.concepts import lexical_entry
from okfbuild.lookup import lookup_word
from okfbuild.okf import mapping_fields
from okfbuild.query import LIST_FIELDS, add_display_arguments, add_filter_arguments, concept_types, find_concepts, list_mode_report, print_matches
from okfbuild.wiring import LSJ_DUMP_FILES, default_source_bundle, full_source_bundle, lsj_dump_missing

_DEFAULT_PERIODS = ["homeric", "attic", "modern"]


def _repo_root() -> Path:
    return Path(__file__).parent.parent


def _lsj_dump_dir() -> Path:
    """data/lsj, for `lookup --lsj-dump`. Stops when a file is missing: a word that stands in it would be cached as absent."""
    folder = _repo_root() / "data" / "lsj"
    missing = lsj_dump_missing(folder)
    if missing:
        print(f"--lsj-dump needs the whole LSJ dump: {missing} of {LSJ_DUMP_FILES} files are missing in {folder} (see data/lsj/README.md)", file=sys.stderr)
        raise SystemExit(1)
    return folder


def _cmd_lookup(args: argparse.Namespace) -> None:
    dump = _lsj_dump_dir() if args.lsj_dump else None
    sources = default_source_bundle(_repo_root(), lsj_tei_xml_dir=dump)
    results = lookup_word(args.word, sources, pos=args.pos)
    if not results:
        print(f"No source has anything for {args.word!r}.")
        return
    for source_name, result in results.items():
        print(f"\n== {source_name} ==")
        print(result)


def _cmd_build(args: argparse.Namespace) -> None:
    sources = default_source_bundle(_repo_root())
    periods = args.period or _DEFAULT_PERIODS
    concept = lexical_entry.build(args.word, args.pos, periods, sources, level=[], tags=[])
    if not concept.extra_frontmatter["periods"]:
        print(f"No attested data for {args.word!r} in any requested period/source.")
        return
    print(concept.body)


def _cmd_query(args: argparse.Namespace) -> None:
    raw = {field: getattr(args, field) for field in LIST_FIELDS}
    report = list_mode_report(_repo_root(), raw, verified=args.verified)
    if report is not None:
        for field, values in report.items():
            print(f"-- {field} --")
            for value, count in values:
                print(f"{value} ({count})")
        return

    matches = find_concepts(
        _repo_root(),
        type=concept_types(args.type),
        level=args.level,
        period=args.period,
        dialect=args.dialect,
        author=args.author,
        source=args.source,
        work=args.work,
        language=args.language,
        verified=args.verified,
    )
    try:
        print_matches(matches, _repo_root(), output=args.output, text=args.print_text)
    except ValueError as error:
        print(error, file=sys.stderr)
        raise SystemExit(2)


def _cmd_cllg(args: argparse.Namespace) -> None:
    """Reads one text of the local CLLG corpus (opt-in, fetched by hand, see
    data/cllg/README.md): the text of one citation, or with --find every
    place of a phrase with its citation."""
    from okfbuild.sources import cllg

    if bool(args.ref) == bool(args.find):
        print("give a citation (e.g. 10.510) or --find PHRASE, not both", file=sys.stderr)
        raise SystemExit(2)
    corpus = Path(args.corpus) if args.corpus else _repo_root() / "data" / "cllg" / "freed-corpus"
    try:
        path = cllg.text_path(corpus, args.text_id)
        if not path.is_file():
            raise FileNotFoundError(f"{path} is missing: fetch the text first (see data/cllg/README.md)")
        if args.ref:
            print(cllg.passage(path, args.ref))
            return
        hits = cllg.find(path, args.find)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(exc.args[0], file=sys.stderr)
        raise SystemExit(1) from None
    for hit in hits:
        print(f"{hit.ref}  {hit.text}")
    print(f"{len(hits)} place(s)")


def _mappings_selection(text: str) -> str:
    """argparse type for --mappings: a name no mapping has is a usage error, not one issue per file."""
    try:
        mapping_fields(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None
    return text


def _report_issues(issues: list, repo_root: Path) -> None:
    """ruff-style: one line per problem, then exit 1 if there was any."""
    for issue in issues:
        print(f"{issue.path.relative_to(repo_root)}: {issue.message}")
    if issues:
        raise SystemExit(1)


def _cmd_check(args: argparse.Namespace) -> None:
    """Validates committed concept files (words/, grammar/, culture/,
    texts/ -- see okfbuild/check.py's module docstring) -- ruff-style: prints one line
    per problem and exits 1 if any are found, silently exits 0 if clean.
    With no path arguments, checks everything; given one or more file or
    directory arguments, scopes to just those. --fix mechanically
    re-renders each checked file that needs it (frontmatter shape,
    footnote-definitions block) and reports what's left afterward -- an
    unresolvable citation or a frontmatter schema violation still needs a
    human fix, never auto-applied."""
    from okfbuild import check

    repo_root = _repo_root()
    paths = check.resolve_targets(repo_root, args.paths)
    if args.fix:
        for path in paths:
            check.fix_file(path, mappings=args.mappings)

    _report_issues([issue for path in paths for issue in check.check_file(path, mappings=args.mappings)], repo_root)


def _cmd_verify(args: argparse.Namespace) -> None:
    """Pins a verification record (who checked, on what date, against what)
    to the current text of each given concept file -- or of every concept
    file under a given directory. The record is only as good as the check
    behind it, which is the caller's job: this command just makes it
    durable. Writes nothing unless every target passes check.check_structure
    (a file that is not well-formed cannot be vouched for); editing a file
    afterwards makes its record stale, which `check` then reports."""
    from okfbuild import check

    repo_root = _repo_root()
    paths = check.resolve_targets(repo_root, args.paths)
    _report_issues([issue for path in paths for issue in check.check_structure(path)], repo_root)

    for path in paths:
        check.record_verification(path, by=args.by, against=args.against)
        print(f"verified {path.relative_to(repo_root)}")


def _cmd_regenerate(args: argparse.Namespace) -> None:
    """Runs the real pipeline against the real Odyssey/Kavafis Ithaki
    course content, writing into this repo's own words/ in place -- the
    same run tests/test_pilot_acceptance.py's pilot_output_dir fixture
    exercises against a scratch directory instead. grammar/ and culture/
    are hand-authored, not touched here -- see `greek-knowledge check`.
    --write is mandatory, not a default-on flag with an opt-out: this is
    the one command in this codebase that can change tracked corpus
    content, so triggering it must always be a deliberate, explicit
    choice, never a default or a side effect of anything else (see the
    module docstring). Review the resulting `git diff` before committing,
    same as any other pilot regen."""
    if not args.write:
        print(
            "Refusing to regenerate without --write: this rewrites the real "
            "words/ content in this repo in place. "
            "Re-run with --write once you mean that.",
            file=sys.stderr,
        )
        raise SystemExit(1)

    from okfbuild import pipeline
    from okfbuild.pilot_content import enrich_nostos_with_beekes

    repo_root = _repo_root()
    env_path = os.environ.get("CREATED_WITH_EEE_PATH")
    created_with_eee_root = Path(env_path) if env_path else repo_root.parent / "created_with_eee"
    if not created_with_eee_root.is_dir():
        print(f"created_with_eee checkout not found at {created_with_eee_root} (set CREATED_WITH_EEE_PATH)", file=sys.stderr)
        raise SystemExit(1)

    course_paths = [
        created_with_eee_root / "ancient_greek" / "odyssey",
        created_with_eee_root / "modern_greek" / "b1greeklanguageandculture" / "kavafis_ithaki",
    ]
    sources = full_source_bundle(repo_root)
    report = pipeline.run(course_paths, out_dir=repo_root, sources=sources)
    enrich_nostos_with_beekes(repo_root, sources)

    print(f"written={report.written} unchanged={report.unchanged} failed={report.failed}")
    for error in report.errors:
        print(f"  error: {error}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(prog="greek-knowledge", description="Explore greek-knowledge-eee's sources.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    lookup_parser = subparsers.add_parser("lookup", help="look up one word across every lemma-keyed source")
    lookup_parser.add_argument("word")
    lookup_parser.add_argument("--pos", default="noun")
    lookup_parser.add_argument(
        "--lsj-dump", action="store_true",
        help="answer a word that data/lsj-cache/ lacks from the local LSJ dump in data/lsj/ (about 270 MB: slow); "
             "the answer, also 'not found', is saved in data/lsj-cache/",
    )
    lookup_parser.set_defaults(func=_cmd_lookup)

    build_parser = subparsers.add_parser("build", help="build (without writing) one Lexical Entry and print its body")
    build_parser.add_argument("word")
    build_parser.add_argument("--pos", default="noun")
    build_parser.add_argument("--period", action="append", help="repeatable; default: homeric attic modern")
    build_parser.set_defaults(func=_cmd_build)

    regenerate_parser = subparsers.add_parser(
        "regenerate", help="regenerate words/ from the real pilot courses (writes to this repo; needs --write)"
    )
    regenerate_parser.add_argument("--write", action="store_true", help="required -- without it, refuses and exits 1")
    regenerate_parser.set_defaults(func=_cmd_regenerate)

    check_parser = subparsers.add_parser(
        "check", help="validate words/grammar/culture/texts content (exits 1 if any problems are found)"
    )
    check_parser.add_argument("paths", nargs="*", help="files or directories to check (default: everything)")
    check_parser.add_argument("--fix", action="store_true", help="mechanically re-render files that need it before reporting")
    check_parser.add_argument(
        "--mappings", type=_mappings_selection, default="auto",
        help="which generated data the scheme (data/okf-scheme.yaml) gives: auto (default), off, or mapping names, comma-separated",
    )
    check_parser.set_defaults(func=_cmd_check)

    verify_parser = subparsers.add_parser(
        "verify", help="record that a concept file was checked against sources (see `check`, and `query --verified`)"
    )
    verify_parser.add_argument("paths", nargs="+", help="concept files or directories to verify")
    verify_parser.add_argument("--by", required=True, help="who checked it -- a person, or an AI reviewer named as such")
    verify_parser.add_argument("--against", action="append", required=True, help="what it was checked against; repeat for several")
    verify_parser.set_defaults(func=_cmd_verify)

    query_parser = subparsers.add_parser("query", help="find grammar/culture/words/texts by level, period, dialect, author, source, work, language")
    add_filter_arguments(query_parser)
    add_display_arguments(query_parser)
    query_parser.set_defaults(func=_cmd_query)

    cllg_parser = subparsers.add_parser(
        "cllg", help="read a TLG text of the local CLLG corpus (opt-in, see data/cllg/README.md): one citation, or --find a phrase"
    )
    cllg_parser.add_argument("text_id", help="e.g. tlg0012.tlg002 (the Odyssey); the ids are on the corpus index page")
    cllg_parser.add_argument("ref", nargs="?", help="a citation: 10.510 (book 10, line 510), 10 (all of book 10), 209 (a page)")
    cllg_parser.add_argument("--find", metavar="PHRASE", help="every place of PHRASE, with its citation; case, accents and breathings are ignored")
    cllg_parser.add_argument("--corpus", help="the sparse clone of the corpus (default: data/cllg/freed-corpus)")
    cllg_parser.set_defaults(func=_cmd_cllg)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
