# GitHub Upload and Common Commands

This guide shows how to upload this project to GitHub and how to use the most important Git commands later.

Repository target:

https://github.com/ahmedabdelmlak/PFE_ai_market_place.git

---

## 1. First upload (one-time setup)

Run these commands from the project root:

```bash
git init
git branch -M main
git remote add origin https://github.com/ahmedabdelmlak/PFE_ai_market_place.git
git add .
git commit -m "Initial upload"
git push -u origin main
```

If `origin` already exists:

```bash
git remote set-url origin https://github.com/ahmedabdelmlak/PFE_ai_market_place.git
```

---

## 2. Daily workflow (future updates)

Use this every time you want to save new changes:

```bash
git status
git add .
git commit -m "Short clear message about what changed"
git push
```

Recommended commit message style:

- `fix: sandbox output rendering in marketplace`
- `feat: add model params guide in developer page`
- `docs: update publish model tutorial`

---

## 3. Get latest changes before working

```bash
git pull origin main
```

If you work with branches:

```bash
git checkout main
git pull origin main
git checkout -b feature/your-change-name
```

---

## 4. Branch workflow (recommended)

Create a feature branch:

```bash
git checkout -b feature/sandbox-fix
```

Push it:

```bash
git push -u origin feature/sandbox-fix
```

Then open a Pull Request on GitHub to merge into `main`.

---

## 5. Useful commands reference

```bash
git status                 # show changed files
git log --oneline --graph # compact history
git diff                   # unstaged changes
git diff --staged          # staged changes
git branch                 # list local branches
git branch -a              # list local + remote branches
git remote -v              # list remotes
```

---

## 6. Fix common problems

### A) Push rejected (non-fast-forward)

```bash
git pull --rebase origin main
git push
```

### B) Wrong file added by mistake (before commit)

```bash
git restore --staged path/to/file
```

### C) Change last commit message

```bash
git commit --amend -m "new message"
git push --force-with-lease
```

Use force push only when necessary.

---

## 7. Good habits

- Pull before starting work.
- Commit small logical changes.
- Write clear commit messages.
- Push frequently to avoid losing work.
- Use branches for risky or big features.
