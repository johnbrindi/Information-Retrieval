# How to contribute (step by step)

## 1. One-time setup
1. Send John your GitHub username. Accept the collaborator invite you get by email.
2. Clone and install:
   ```bash
   git clone https://github.com/johnbrindi/Information-Retrieval.git
   cd Information-Retrieval
   python3 -m venv .venv
   source .venv/bin/activate          # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. The data is already in `data/`; nothing to download. Check that everything works:
   - `python data/verify_data.py` ends with `All counts match the published collection`
   - `python data/starter.py` prints P@10 0.2200, MAP 0.2689, nDCG@10 0.3373
   - `python -m pytest` passes

**Cloned before 9 December?** Run `git checkout main && git pull`, then `git checkout your-branch && git merge main`.

## 2. For each task
```bash
git checkout main
git pull                                   # get everyone's latest work
git checkout -b task3-boolean              # branch name = task number + short name
# ... edit ONLY your task's files, add a test ...
python -m pytest                           # all tests must pass
git add ubasearch/boolean.py tests/test_boolean.py
git commit -m "Task 3: intersect, union and and_not"
git push -u origin task3-boolean
```
Then on GitHub: **Compare & pull request** → base `main` → title `Task 3: ...` → **Create**.
Someone else reviews it and merges it. **Never push directly to `main`.**

## 3. If `main` changed while you were working
```bash
git checkout main && git pull
git checkout task3-boolean && git merge main   # fix any conflicts, run the tests, push again
```

## Rules
- Don't rename functions in the stubs.
- Don't edit the files in `data/`. Don't commit `.venv/` or `*.pkl` (`.gitignore` already skips them).
- Code copied from the internet or the lecture notes must be credited in a comment.
- Commit messages start with the task number: `Task 5: BM25 scoring`.
