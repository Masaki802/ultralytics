---
name: ultralytics-planning
description: Plan any Ultralytics repository change using its architecture, contribution rules, tests, docs, and CI conventions.
disable-model-invocation: true
---

# Ultralytics Planning

Invoke this Skill as `/ultralytics-planning <work reference or goal>`. The input may be a Linear identifier, issue URL,
bug report, feature request, refactor goal, test gap, documentation task, or plain-language objective.

This Skill is reusable across Ultralytics work, but intentionally specific to this repository. Its purpose is to help a
new engineer produce a convention-correct design without reading the whole codebase first. It is planning-only: do not
edit product code, implement, test, commit, push, create branches, open pull requests, or change external records.

## 1. Understand the requested outcome

1. Restate the user problem and desired behavior in plain language.
2. Identify success criteria, constraints, non-goals, and any affected user-facing API.
3. If a connected Linear item is supplied, read it in read-only mode and verify its identifier and acceptance criteria.
   A work item is not required when the plain-language request is sufficient.
4. Ask only questions whose answers would materially change the design; record smaller uncertainties as assumptions.

## 2. Apply Ultralytics authority

Read the repository's `AGENTS.md`, relevant sections of `CONTRIBUTING.md`, and the nearest applicable Cursor Rules before
designing the change. Apply these Ultralytics-specific defaults:

- Solve the problem in the existing owner. Prefer deleting, replacing, or extending existing code over adding a
  parallel abstraction, wrapper, helper, or new file.
- Search for an existing pattern before proposing anything new, and keep the contribution narrowly scoped.
- Preserve existing behavior and public compatibility unless the approved requirement explicitly changes them.
- For a new feature, confirm the required prior maintainer discussion and approval; clearly flag when the demo has no
  real upstream approval.
- Place new feature tests in an existing test file. Prefer focused, synthetic, offline coverage when it can prove the
  behavior without weights, network access, or GPU.
- Follow the repository's Google-style docstrings and type conventions for public Python APIs.
- Include user documentation and generated-reference implications when a public API changes.
- Derive formatting, focused test, and CI commands from `pyproject.toml`, `.github/workflows/ci.yml`, `AGENTS.md`, and
  nearby tests instead of inventing commands.
- Never plan a push to `main` or a force push. Implementation must occur in the approved feature worktree and branch.

When instructions conflict, surface the conflict and ask for a decision instead of silently choosing one.

## 3. Discover the smallest relevant repository context

Use repository search and, when useful, the read-only `convention-scout` subagent to find only what the task needs:

1. the existing module, class, method, or documentation page that owns the behavior;
2. a nearby implementation pattern to reuse;
3. the existing test file and fixtures that best match the change;
4. public docs, callers, and forwarding paths affected by the proposed contract;
5. the smallest local validation commands and relevant CI jobs;
6. compatibility, performance, task-family, and contribution-approval risks.

Cite repository-relative paths and symbols so a new engineer can verify every conclusion. Do not edit files.

## 4. Produce a convention-correct plan and design

Return a concise result containing:

1. **Goal and current behavior**
2. **Recommended design**, including why it belongs in the selected owner and which existing pattern it follows
3. **Files and symbols likely to change**, with a reason for each
4. **Acceptance criteria** that can be tested
5. **Validation**, starting with the smallest focused check and ending with applicable CI
6. **Compatibility, performance, and edge-case risks**
7. **Non-goals**, especially tempting wrappers, broad refactors, or unrelated cleanup
8. **Dependencies and approvals**, including upstream feature approval when relevant
9. **Open questions and assumptions**

Derive the Linear identifier from the connected issue and use `artifacts/<identifier>/` exclusively for this feature's
generated records. Never reuse or overwrite another identifier's folder. In Cursor Plan mode, place the
convention-correct design in the generated `.plan.md` so the engineer can review it and use Cursor's **Build** action.
Outside Plan mode, write `artifacts/<identifier>/plan.md` only when a persistent artifact is requested, and also write
`artifacts/<identifier>/design.md` when a public contract or meaningful design choice is involved. Do not create
approval, test-evidence, review, or readiness artifacts during planning.

## 5. Stop before implementation

Explain what is ready to build and what remains unresolved, then stop for review. In Cursor Plan mode, the engineer
approves implementation by clicking **Build** on the reviewed `.plan.md`; no follow-up approval prompt is required.
Outside that UI flow, require explicit approval before editing files.
