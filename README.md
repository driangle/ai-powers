# ai-powers

A collection of Claude Code skills for PR workflows and git automation.

## Install

From inside Claude Code interactive mode:

```
# Add the marketplace
/plugin marketplace add driangle/ai-powers

# Install a plugin
/plugin install <plugin_name>@driangle-ai-powers
```

Available plugins: `pr-workflow`, `codebase-analysis`, `codebase-ops`, `release`, `planning`, `execution`, `retrospective`, `machine-ops`, `audio`, `pages`, `chess`

## Skills

### pr-workflow

- **change-recap** - Recap what changed in a repo, folder, team (ticket prefix) or product area over a timeframe, typically the week on Fridays: derives the organisation, team and tracker from context (asking only for what's missing), collects the merged PRs with `gh`, sets aside bot, dependency and cancelled-out revert PRs, groups related PRs into one item each by tracker initiative and project where known and otherwise by category, leads each with its effect in plain language for developers and managers, credits who built and reviewed it, flags half-merged changes and work behind feature flags, builds an HTML page and offers to publish it as a private Artifact
- **commit** - Stage and commit all uncommitted changes with an auto-generated conventional commit message
- **commit-msg** - Generate conventional commit messages from staged changes
- **pr-open** - Open GitHub PRs with auto-generated titles and descriptions
- **pr-description** - Generate concise PR descriptions from diffs
- **pr-explainer** - Explains a pull request to a reviewer before they review it: reads the description, linked tickets, diff and surrounding code at the head commit, then publishes an interactive explainer page (the gist, concrete cases, where it hooks in, flag modes, a playground for pure heuristics, a short animation (SVG scene on a GSAP timeline, Three.js or a Remotion video) when a concept is clearer in motion, review order, places to look at closely, questions for the author) and gives a short review guide in chat
- **pr-metrics** - PR health report for Linear projects or a list of PRs: collects the PRs linked from the projects' tickets, measures review speed stage by stage (time before review, time to first review, review to approval, approval to merge), PR size, throughput, open PRs per author, stacked PR wait, review rounds and depth, follow-up fixes, reverts, CI failures and reviewer load per project and repository, lists the PRs behind each number, and renders an HTML report to publish as an Artifact
- **pr-review** - Review GitHub PRs and present author-addressed findings, each with an id, blockers clearly marked, an approve or request-changes verdict, a follow-up mode that checks which of your comments were addressed, and, when asked, posting the findings as a pending review with structured comments; dependency-upgrade PRs (Dependabot, Renovate, security bumps) get a dedicated mode that diffs the lockfiles into depth-bounded review tiers (catching collateral re-resolutions and overrides), downloads and diffs the published releases of the target and the risky transitive changes, reads the advisory's fix, and checks every change against how the app uses the library (script-backed `depdiff`, via `uv`)
- **pr-review-panel** - Review a PR with a panel of independent reviewers (3 by default) running pr-review concurrently in one shared worktree, then merge their findings into a single pr-review-style review: groups findings by cause, shows each one's agreement count, checks minority findings against the code, sends disputed severities, contradictions and doubtful findings to a fresh arbiter agent, and lists the disagreements, dropped findings and access problems
- **pr-review-report** - Generate a Slack-friendly triage report of open PRs for a team, author, or set of repos (script-backed, deterministic)
- **pr-triage** - Pure-prompt variant of pr-review-report: same Slack-ready triage output driven by `gh` calls and prompt-embedded bucketing rules, no helper script
- **pr-stack** - Split large feature branches into smaller, stacked PRs
- **rebase-merge** - Rebase the current branch onto a target branch, resolve conflicts, validate with the project's conventional checks, then fast-forward merge (aborts if fast-forward isn't possible); always finishes back on the original branch
- **sync-worktrees** - Synchronize worktrees with main: rebase each worktree branch onto main, validate it with the project's conventional checks, fast-forward merge it into main, then fast-forward all branches back up to the final main; each worktree ends on the branch it started on

### codebase-analysis

- **api-review** - Review a library's public API for clarity, consistency, composability, predictability, edge-case handling, and correctness
- **audit** - Perform a comprehensive codebase audit covering security, privacy, data integrity, architecture, and code quality
- **audit-docs** - Audit documentation coverage: discover CLI commands, APIs, config options, and features, then cross-reference against docs to find gaps and stale content
- **dead-code** - Find dead code: unused exports, orphaned files, unreachable code paths, unused dependencies, and stale artifacts
- **oddities** - Scan a scope of code (directory, module, branch diff) for unconventional, strange, questionable, or opaque things — latent bugs, unexpected complexity, inconsistencies, odd design, and library/API workarounds; produces a prioritized reading list, not a refactor plan
- **refactor-plan** - Produce a ranked refactoring plan for the code you just worked with, each suggestion tagged with priority and effort and sorted most- to least-recommended; grounded in files touched during the session, meant to run right after a task
- **test-audit** - Audit test suites for legitimacy: detect tautologies, over-mocking, trivially-passing assertions, and misleading coverage

### codebase-ops

- **refactor** - Structured refactoring: extract module, split file, inline, rename, simplify, decouple, reorganize
- **migrate** - Perform codebase migrations: upgrade dependencies, swap libraries, adopt new APIs or patterns
- **triage-dependabot** - Triage Dependabot alerts: group by package, find high-payoff upgrades and removal candidates, then plan a fix
- **setup-targets** - Bootstrap a project's checks: standardized build targets (compile, lint, format-check, test, build) per project, enforced lint standards (max 200 lines/file, max 50 lines/function, layered imports), top-level check/check-lite, pre-commit hook running check-lite, and CI running check

### release

- **release** - Create versioned releases with automated version bumps, tagging, release notes, and GitHub release publishing

### planning

- **next-ticket** - List your open Linear tickets and recommend the one to work on next, optionally scoped to a project or topic; checks blocking relations and then reads each candidate's description for deferrals, open decisions and outside blockers that relations miss, and reports the pick, why, and why not the others
- **spec-decompose** - Decompose specs, requirements, or design docs into actionable task files

### execution

- **dispatch** - Coordinate a backlog (taskmd tasks, Linear tickets, or Jira issues) across parallel sessions: settle an exit condition, start one session per task (default `/work <id>` for taskmd) only for tasks that are unblocked and need no human input, never run two that touch the same area, cap concurrency by machine load, keep a ledger that survives context summaries, verify each landing (commit or PR) before counting it, refill slots as sessions finish, message only the sessions whose tasks changed, and stop when landed plus running reaches the target
- **fix-feedback** - Address bug reports or feature feedback with a test-first workflow: reproduce with a failing test, then fix
- **work** - Pick up the next task, name the session after it (when the app supports renaming), execute it, verify it, reconcile the backlog, mark it complete, and commit; isolates the work in a per-task git worktree (`.claude/worktrees/<id>` on `task/<id>`) when the task has an id or is substantial, initializes it with the project's dependency install and any gitignored config it needs, then rebases, validates, fast-forward merges it into `main` and removes the worktree — unless the user asks not to merge

### retrospective

- **reflect** - End-of-session retrospective driven by the real session transcript, not memory: locates the transcript (via `vibeview` if installed, otherwise from `~/.claude/projects/`), mines it for failed tool calls, retry loops, file churn, slow calls and the steering log of user corrections, classifies each finding by kind with its cost and counterfactual, reports for approval, then files the durable lessons as a dated reflection note plus tasks or `CLAUDE.md` rules
- **skill-scout** - Scout the real session transcript for work worth turning into a skill (hand-run procedures, steps the user dictated, instructions repeated across turns or sessions, knowledge that took effort to find, throwaway scripts); check each candidate against the installed skills and cheaper options (nothing, a `CLAUDE.md` line, a hook, extending an existing skill), propose only the new skills that clear the bar with a trigger, outline and transcript evidence, then hand the approved ones to `skill-creator`

### machine-ops

- **disk-cleanup** - Free disk space on macOS: survey usage, size the regenerable caches (monorepo build caches, Docker, npm/pnpm/Yarn/pip/uv/Homebrew, Xcode, app caches, stale `node_modules`, Claude Code worktrees), let the user pick what to clear, then report the space before and after; never touches personal files

### audio

- **vst** - Know the VST3 and Audio Unit plugins installed on a Mac: a cached catalog of which ones open and make sound outside a DAW, every parameter and preset file of each, and auditions that render a fixed test into a WAV, a spectrogram and plain-word measurements (brightness, attack, release, pitch tracking, stereo width, reverb tail), plus a notes file for the user's own descriptions. Script-backed (pedalboard via `uv`); macOS only
- **supercollider-vst** - Write SuperCollider synths and scores that run VST plugins through the VSTPlugin extension: the SynthDef and controller pattern, sandbox mode, MIDI and patterns, parameters by name or swept from a UGen by index, presets, and offline rendering with `Score.recordNRT`; with a live and an NRT example checked on a real machine

### pages

- **local-page** - Build a local web page about whatever matters in the session (a plan, analysis, decision, report, dataset or explainer) as one self-contained HTML file that works offline from disk, in the form the content calls for (explainer, dashboard, calculator, checklist, timeline, comparison or a mix); asks when the scope or page type is unclear, links it from the source document, checks it in a browser at phone width and in dark mode, keeps it updated in place as later work in the session changes what it shows (unless the user says not to), and keeps it local unless the user asks to publish

### chess

- **chess-stats** - Look up a player's Chess.com ratings, records and games through the public API, with no sign-in: current and peak ratings, rating by month, recent games, results by opening, color and time of day, how games ended, and the moves of any game. Asks for your username once and saves it in `~/.config/chess-stats/`. Script-backed (plain Python 3)

## Agents

### planning

- **backlog-reconciler** - Reconciles the task backlog with what actually happened during a task — postponed, shifted, missing and follow-up work. Spawned by `work` before a task is completed; decides each loose end's disposition on a cheapest-first ladder (already covered → fix now → drop → amend an existing task → file a new one), retires tasks the finished work made obsolete, and reports back the ids it touched with a net-change line. It holds the bar on backlog growth rather than filing everything it is handed.
