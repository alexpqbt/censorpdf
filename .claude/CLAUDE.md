# censorpdf — project instructions

## Scope and implementation
- Build an MVP. Do not overengineer. Do not perform premature optimization.
- Follow `.claude/PLAN.md`. Do not add anything listed under its "Out of scope" section unless asked.
- Work through `.claude/TASKS.md` in order. Implement step by step, verify each step, and tick completed checkboxes.

## Tooling
- Use uv for everything: `uv add` for dependencies, `uv run` to execute (`uv run pytest`, `uv run censorpdf ...`).
- Python 3.12. Use `import pymupdf`, not the deprecated `fitz`.
- Shell is Windows PowerShell 5.1: inline `python -c` scripts with quotes break. Write multi-line scripts to a file instead.

## Commits
- Group commits by files/folders that are similar in task or function.
- Never commit PDFs or detection JSON files (they may contain personal data); `.gitignore` covers them.
