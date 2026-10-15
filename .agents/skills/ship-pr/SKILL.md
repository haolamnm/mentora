---
name: ship-pr
description: Prepare, push, and open a GitHub Pull Request using the GitHub CLI (gh). Use whenever the user asks to ship code, open a pull request, create a PR, or push their branch to GitHub.
---

# Professional Ship-PR Workflow

Use this skill to automate branch preparation, remote pushing, and Pull Request creation via the GitHub CLI (`gh`) following Software Engineering best practices.

## Core Rules

1. **Pre-flight Quality Verification**:
   - Run existing build scripts (e.g., `./scripts/build_docs.sh`), linters, or test suites to ensure everything builds without errors before pushing.
   - Verify that the local git working tree is committed and clean (`git status`).
2. **Branch Management**:
   - Do not push experimental or feature changes directly to `main` when a PR review flow is expected.
   - If on `main` and creating a PR, switch to a descriptive feature branch:
     ```bash
     git checkout -b <type>/<short-description>
     ```
3. **Push to Remote**:
   - Push the branch with upstream tracking set:
     ```bash
     git push -u origin <branch-name>
     ```
4. **Create PR via GitHub CLI (`gh pr create`)**:
   - Use Conventional Commit format for the PR title: `<type>(<scope>): <summary>`.
   - Provide a clean markdown body covering Summary, Context, and Verification:
     ```markdown
     ## Summary
     - <Bullet point of primary changes>

     ## Context
     - <Rationale or linked issue/feature>

     ## Verification
     - <How changes were verified, e.g., build passing, manual testing>
     ```
   - Execute:
     ```bash
     gh pr create --title "<Title>" --body "<Body>"
     ```
5. **Report Result**:
   - Present the returned PR URL clearly to the user.
