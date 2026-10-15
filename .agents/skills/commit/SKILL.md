---
name: commit
description: Prepare, format, and execute clean, professional git commits following Software Engineering Conventional Commit standards. Use whenever the user asks to commit changes, save progress to git, or write a git commit message.
---

# Professional Git Commit Workflow

Use this skill to inspect, stage, and commit code and documentation changes cleanly, consistently, and professionally.

## Core Rules

1. **Strictly 100% English**: All commit messages must be written in professional English.
2. **Never add Co-Author trailers**: Do NOT append `Co-authored-by`, `Signed-off-by`, or AI assistant metadata unless explicitly requested by the user.
3. **Conventional Commits Standard**: Use standard types with optional lowercase scope:
   - `feat(scope): ...` for new features or user-facing capabilities.
   - `fix(scope): ...` for bug fixes or corrections.
   - `docs(scope): ...` for documentation additions or edits.
   - `refactor(scope): ...` for code refactoring without behavior changes.
   - `test(scope): ...` for adding or modifying tests.
   - `chore(scope): ...` for maintenance, build configs, dependencies, etc.
4. **Subject Line**:
   - Imperative mood (e.g., "add", "update", "fix", NOT "added", "updating", "fixes").
   - Maximum 72 characters.
   - No trailing period.
5. **Body**:
   - Separate from the subject with a blank line.
   - Bullet points explaining the "what" and "why" behind non-trivial changes.

## Step-by-Step Execution

1. **Inspect Status & Changes**:
   ```bash
   git status
   git diff --stat
   ```
2. **Stage Intended Files**:
   - Stage specific files or directories to avoid committing unwanted artifacts or temporary cache:
   ```bash
   git add <path/to/files>
   ```
3. **Execute Commit**:
   ```bash
   git commit -m "<type>(<scope>): <short summary>

   - <Bullet point 1 explaining key change>
   - <Bullet point 2 explaining context or rationale>"
   ```
4. **Verify Commit**:
   ```bash
   git log -1 --stat
   ```
