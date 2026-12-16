
"""Task 2 - see TASKS.md. Run with: python -m scripts.build_index

Builds the positional inverted indexes over the Cranfield collection, saves
them to disk (index/index_<name>.json), reloads each one to check that it is
identical to the one just built, and prints the index statistics for the
report. Run it from the repository root.
"""
from ubasearch.cranfield import load_collection
from ubasearch.index import INDEX_DIR, build_all, print_stats


def main():
    docs = load_collection()[0]
    print(f"Parsed {len(docs)} documents. Building indexes...\n")
    indexes = build_all(docs)          # build, save, reload, compare
    print_stats(indexes)
    print(f"Indexes saved in {INDEX_DIR}")


if __name__ == "__main__":
    main()