# Git & GitHub Guide

A step-by-step guide to publishing **seo-keyword-agent-hf** as a public repository and maintaining it afterwards.

## 1. Prerequisites

- Git installed — check with `git --version`. If missing, install from https://git-scm.com or `brew install git` on macOS.
- A GitHub account.
- The project on your machine at `seo-keyword-agent-hf/`.

## 2. Pre-flight: never commit secrets

Your HuggingFace token lives in `.env`, which **must not** be committed. The repo's `.gitignore` already excludes it, but verify before your first commit:

```bash
cd seo-keyword-agent-hf
git init
git status
```

In the `git status` output you should see `.env.example` listed but **not** `.env`. If you ever see `.env`, stop and confirm `.gitignore` contains a `.env` line before continuing. If a token is ever committed, rotate it immediately at https://huggingface.co/settings/tokens.

Files intentionally ignored: `.env`, `.venv/`, `data/` (the local Chroma store), and `__pycache__/`.

## 3. First commit

```bash
git add .
git commit -m "Initial commit: SEO keyword agent (HuggingFace + LangGraph)"
git branch -M main
```

## 4. Create the GitHub repository

On GitHub: **New repository** → name it `seo-keyword-agent-hf` → choose **Public** → do **not** add a README, .gitignore, or license (you already have them) → **Create repository**.

## 5. Connect the remote and push

GitHub now uses a personal access token (PAT) or SSH instead of a password.

**Option A — HTTPS (simplest):**

```bash
git remote add origin https://github.com/<your-username>/seo-keyword-agent-hf.git
git push -u origin main
```

When prompted for a password, paste a **Personal Access Token** (create one at GitHub → Settings → Developer settings → Personal access tokens → *Fine-grained tokens*, with `Contents: Read and write` on this repo).

**Option B — SSH (no password prompts once set up):**

```bash
# one-time: create a key and add the public key at github.com/settings/keys
ssh-keygen -t ed25519 -C "you@example.com"
cat ~/.ssh/id_ed25519.pub   # copy this into GitHub

git remote add origin git@github.com:<your-username>/seo-keyword-agent-hf.git
git push -u origin main
```

After the push, refresh the GitHub page — your code, README, and license are live. CI (`.github/workflows/ci.yml`) runs lint + tests automatically and needs no secrets.

## 6. Day-to-day workflow

```bash
git status                        # see what changed
git add <files>                   # stage specific files (or: git add .)
git commit -m "Describe change"   # commit
git push                          # push to GitHub
```

Write commit messages in the imperative mood ("Add score display", "Fix token check"), keeping the summary under ~50 characters.

## 7. Recommended branch + PR workflow

For anything non-trivial, branch instead of committing to `main`:

```bash
git checkout -b feature/keyword-export
# ...make changes...
git add . && git commit -m "Add CSV export for keywords"
git push -u origin feature/keyword-export
```

Then open a **Pull Request** on GitHub. CI runs on the PR; merge once it's green. This keeps `main` always releasable and is the norm contributors will expect.

On GitHub, consider enabling **branch protection** on `main` (Settings → Branches): require a PR and passing CI before merging.

## 8. Tagging releases

When you reach a milestone:

```bash
git tag -a v0.1.0 -m "First public release"
git push origin v0.1.0
```

Then draft a **Release** on GitHub from that tag with notes on what's included.

## 9. Making the repo contributor-friendly (optional)

Consider adding: a `CONTRIBUTING.md` (how to set up the dev env and run tests), issue templates under `.github/ISSUE_TEMPLATE/`, and topics/tags on the repo (`seo`, `langchain`, `langgraph`, `fastapi`, `huggingface`) so people can find it.

## 10. Common issues

| Symptom | Cause / Fix |
| --- | --- |
| `.env` shows in `git status` | `.gitignore` missing a `.env` line, or `.env` was already tracked. Run `git rm --cached .env` then commit. |
| `remote origin already exists` | You added it before. Update it: `git remote set-url origin <url>`. |
| Push rejected (`non-fast-forward`) | Remote has commits you don't. `git pull --rebase origin main`, resolve, then push. |
| Authentication failed (HTTPS) | Use a Personal Access Token as the password, not your account password. |
| Committed a secret by accident | Rotate the token immediately; then remove it from history (e.g. `git filter-repo`) before the repo is cloned by others. |
| Large `data/` or `.venv/` pushed | They should be gitignored. If already tracked: `git rm -r --cached data .venv` then commit. |

## Quick reference

```bash
git init                 # start tracking a folder
git add .                # stage all changes
git commit -m "msg"      # save a snapshot
git remote add origin U  # link to GitHub (U = repo URL)
git push -u origin main  # first push (sets upstream)
git push                 # subsequent pushes
git checkout -b name     # new branch
git pull                 # fetch + merge remote changes
git log --oneline        # compact history
```
