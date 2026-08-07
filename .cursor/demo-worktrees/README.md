# Demo Worktree Runbook

The demo uses one feature branch and one worktree. Phase-specific and practice worktrees are intentionally not
pre-created because identical copies do not provide meaningful recovery.

## Create the demo worktree

Start in `ultralytics-cursor-artifacts` and run exactly:

```bash
IDENTIFIER="{{identifier}}"
git worktree add -b "feature/${IDENTIFIER}" "../feature/${IDENTIFIER}" HEAD
cp -R .cursor artifacts automation "../feature/${IDENTIFIER}/"
git -C "../feature/${IDENTIFIER}" add .cursor automation artifacts
git -C "../feature/${IDENTIFIER}" commit -m "chore: add Cursor workflow for ${IDENTIFIER}"
git -C "../feature/${IDENTIFIER}" push -u origin "feature/${IDENTIFIER}"
```

The first command creates the branch from the current `HEAD` and places the worktree in a sibling directory. The second
copies the Cursor workflow folders into it so the local Skill, Rules, Hooks, and Automation documentation are available.
The lightweight visual-test app remains outside the repository at `../../ultralytics-visual-test/` relative to a feature
worktree.
The remaining commands commit that workflow baseline and push the feature branch to `origin`. Before running them,
verify that `origin` is the `Masaki802/ultralytics` fork. Product implementation starts only after this baseline commit.

Verify it from `ultralytics-cursor-artifacts`:

```bash
git -C "../feature/${IDENTIFIER}" branch --show-current
git -C "../feature/${IDENTIFIER}" rev-parse HEAD
git -C "../feature/${IDENTIFIER}" status --short
```

All live phases reuse this worktree. Record genuine evidence as it is produced; do not manufacture phase snapshots.

## Blocker handling

1. Stop the blocked command or Agent.
2. Record the current branch, `git status --short`, and the failing output.
3. Do not reset, delete, overwrite, or switch away from the failed state merely to make the demo pass.
4. Correct the problem in the same worktree when time permits.
5. Otherwise, show clearly labeled pre-captured evidence and disclose its timestamp and freshness limits.
6. Re-read Slack, Linear, and GitHub state before continuing.
