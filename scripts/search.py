"""Task 8 - command-line search. Run with: python -m scripts.search

Type a query and see the top 10 documents with their number, title and a
snippet. Queries with AND, OR, NOT or "quotes" use Boolean search; anything
else is ranked. Commands: :ranked, :boolean, :auto, :feedback, :help, :quit.

One query without the interactive loop:
    python -m scripts.search "heat transfer in boundary layers"
"""
import sys

from ubasearch.engine import SearchEngine
from ubasearch.snippets import make_snippet

BOLD, DIM, RESET = ("\033[1m", "\033[2m", "\033[0m") if sys.stdout.isatty() else ("", "", "")

HELP = f"""{BOLD}How to search{RESET}
  heat transfer in boundary layers      ranked search (best documents first)
  wing AND lift AND NOT supersonic      Boolean search (operators in capitals)
  "boundary layer" OR (heat AND wall)   phrases in quotes, brackets allowed
{BOLD}Commands{RESET}
  :ranked  :boolean  :auto   choose the search mode (now shown in the prompt)
  :feedback                  turn Rocchio feedback on or off for ranked search
  :help  :quit"""


def show(result):
    if result.message:
        print(f"  {result.message}")
    if result.unknown_terms:
        print(f"  {DIM}Not in the collection: {', '.join(result.unknown_terms)}{RESET}")
    if not result.hits:
        return
    words = result.query.replace('"', " ").split()
    for hit in result.hits:
        score = f"{hit.score:.3f}" if hit.score is not None else "match"
        print(f"\n{hit.rank:>3}. {BOLD}[{hit.doc_id}] {hit.title}{RESET}  {DIM}({score}){RESET}")
        snippet = make_snippet(hit.text, words, mark=lambda w: f"{BOLD}{w}{RESET}")
        print(f"     {snippet or DIM + '(no abstract)' + RESET}")
    print(f"\n  {DIM}{len(result.hits)} of {result.total} matching documents · "
          f"{result.model} · {result.seconds * 1000:.0f} ms{RESET}")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    print("Loading the indexes ...", flush=True)
    engine = SearchEngine()
    if argv:
        show(engine.search(" ".join(argv)))
        return
    mode = "auto"
    print(f"UBaSearch: {len(engine.ranking_index.doc_len)} Cranfield documents, ranking with {engine.model}.")
    print("Type :help for examples, :quit to leave.")
    while True:
        try:
            label = mode + ("+feedback" if engine.feedback and mode != "boolean" else "")
            query = input(f"\n{label}> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query in (":quit", ":q", ":exit"):
            break
        if query == ":help":
            print(HELP)
        elif query in (":ranked", ":boolean", ":auto"):
            mode = query[1:]
            print(f"  Mode: {mode}")
        elif query == ":feedback":
            if engine.feedback_available:
                engine.feedback = not engine.feedback
                print(f"  Rocchio feedback {'on' if engine.feedback else 'off'}")
            else:
                print("  Rocchio feedback needs BM25 (Task 5), which is not available yet.")
        elif query.startswith(":"):
            print("  Unknown command. Type :help.")
        else:
            show(engine.search(query, mode))


if __name__ == "__main__":
    main()
