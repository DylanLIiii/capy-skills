# Capy Skills

A Capy plugin that bundles **125 agent skills** from six public skill repositories: pstack, Matt Pocock, Emil Kowalski, heydamir/unslop, pbakaus/impeccable, and vercel-labs/agent-browser.

## Install in Capy

Open **Settings → MCP & plugins → Add your own → GitHub repository** and paste:

```text
https://github.com/DylanLIiii/capy-skills
```

Or use the direct install link:

```text
https://capy.ai/settings/mcp?github=https://github.com/DylanLIiii/capy-skills
```

The plugin is a standard Agent Plugins 1.1.0 package: `plugin.json` at the root and one folder per skill under `skills/<name>/SKILL.md`. Capy reads the skills on cloud machines where the plugin is available. Click **Sync** on the plugin page to pull updates after this repository changes.

## Syncing

The [Sync upstream skills](.github/workflows/sync-upstream.yml) workflow runs daily at 03:00 UTC and can be triggered manually from the Actions tab. It clones the six upstream repositories, rebuilds `skills/`, `licenses/`, `plugin.json`, `README.md`, and `THIRD_PARTY_NOTICES.md`, validates every skill, bumps the plugin patch version when something changed, and commits the result to `main`.

To run the same sync locally:

```bash
python3 scripts/sync.py
```

Pass `--check` to see whether an update is available without writing files.

## Sources

| Source | Path | Skills | License |
| --- | --- | ---: | --- |
| [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills) | `pstack/skills` | 60 | MIT |
| [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills) | `skills` | 39 | MIT |
| [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/main/skills) | `skills` | 23 | MIT |
| [heydamir/unslop](https://github.com/heydamir/unslop/tree/main/skills/unslop) | `skills/unslop` | 1 | CC-BY-4.0 |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/main/cursor-plugin/skills/impeccable) | `cursor-plugin/skills/impeccable` | 1 | Apache-2.0 |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) | `skills/agent-browser` | 1 | Apache-2.0 |

Counts reflect the current upstream contents at the last sync. The repository is refreshed automatically by the sync workflow.

## Naming collisions

Four skill names exist in more than one source. Following the Magpie naming convention, the Matt Pocock versions keep the bare names and the others are suffixed with their author:

| Original name | Included as | Source |
| --- | --- | --- |
| `tdd` | `tdd` | mattpocock/skills |
| `tdd` | `tdd-backnotprop` | cursor/plugins · pstack/skills |
| `teach` | `teach` | mattpocock/skills |
| `teach` | `teach-backnotprop` | cursor/plugins · pstack/skills |
| `prototype` | `prototype` | mattpocock/skills |
| `prototype` | `prototype-emilkowalski` | emilkowalski/skills |
| `unslop` | `unslop` | cursor/plugins · pstack/skills |
| `unslop` | `unslop-heydamir` | heydamir/unslop |

Cross-references inside the affected skills are updated to the renamed folders. The `agent-browser` skill's `hidden: true` flag is removed so Capy lists it.

## Skills

### pstack (60)

Source: [cursor/plugins · `pstack/skills`](https://github.com/cursor/plugins/tree/main/pstack/skills)

| Skill | Description |
| --- | --- |
| `architect` | Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'arc... |
| `arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this',... |
| `automate-me` | Use for "automate me", "create/update/refresh my -mode skill", "turn/capture my preferences or working style into a skill", or wanting ag... |
| `benchmark-checklist` | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or ac... |
| `blast-radius` | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running re... |
| `bro` | Restate the last message in plain human language, with no jargon. |
| `correct` | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture first, then types, then a lint whose... |
| `create-formal-verification-skill` | Generate a project-local skill that formally verifies the code where a bug costs the most and tests reach the least, in any language, wit... |
| `create-verification-skill` | Generate a project-local verification skill that drives your app the way a user does — any language, framework, or platform. Use for /cre... |
| `figure-it-out` | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or work a human reviews after... |
| `how` | Use for "how does X work", code walkthroughs before changing something, and placement / ownership / layering questions ("where should thi... |
| `in-your-own-words` | Restate in your own words what you think the user's goals are and what problem they're trying to solve. Use for /in-your-own-words. |
| `interrogate` | Use for "interrogate", "adversarial review", "multi-model review", "challenge this", "stress test this code", "find blind spots", or "tea... |
| `ketchup` | Catch the user up on what changed in this chat since their last message, in plain words and small visuals. List every item waiting on the... |
| `ketchup-video` | Catch the user up like /ketchup, with a short subtitled video of slides for what happened and the waiting calls as text under it. Use for... |
| `maintain-formal-verification-skill` | Bring a project's formal verification back in line with the code after the code changes: find the commits that touched verified code, upd... |
| `maintain-verification-skill` | Periodic pass that keeps a project's verification skill and feature map honest: parallel source readers per feature, one live session dri... |
| `make-bot-ui` | Use when building a custom UI (page, dashboard, buttons) that should wake a Grok Bot over a webhook, when the user must provide a webhook... |
| `no-comments` | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. |
| `no-prose` | Audit unstructured agent-facing prose, replace enforceable rules with code, types, lints, and tests, and prune remaining text by blinded... |
| `poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook, or principle for a task. Type /poteto-help with a quest... |
| `poteto-mode` | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and verified work. Use for pote... |
| `principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you wri... |
| `principle-boundary-discipline` | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, exter... |
| `principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod... |
| `principle-encode-lessons-in-structure` | Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, me... |
| `principle-exhaust-the-design-space` | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase. Build 2-3 competing prototypes and... |
| `principle-experience-first` | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation convenience; ship fewer polished feat... |
| `principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency... |
| `principle-fix-root-causes` | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the s... |
| `principle-foundational-thinking` | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors s... |
| `principle-guard-the-context-window` | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents; keep summaries in... |
| `principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the s... |
| `principle-make-operations-idempotent` | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same en... |
| `principle-migrate-callers-then-delete-legacy-apis` | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old API in the same wave instead... |
| `principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's hea... |
| `principle-model-the-domain` | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files. |
| `principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `principle-outcome-oriented-execution` | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth i... |
| `principle-prove-it-works` | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect t... |
| `principle-redesign-from-first-principles` | Apply when integrating a new requirement into an existing design. |
| `principle-separate-before-serializing-shared-state` | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structura... |
| `principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units th... |
| `principle-subtract-before-you-add` | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and stub references first, then build on... |
| `principle-test-behavior-not-implementation` | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behavior breaks... |
| `principle-type-system-discipline` | Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepre... |
| `recall` | Reconstruct your recent working context from your own chat history, live state, and the shared record (user reports, prior fixes, inciden... |
| `reflect` | Mine the active transcript for durable learnings and route each to a concrete edit on an existing skill. Use when the user says reflect. |
| `reframe` | Teach the expert words for what the operator is building, borrow words from neighboring fields that solved the same problem, then rewrite... |
| `setup-pstack` | Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule... |
| `sharpen` | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |
| `show-me-your-work` | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result).... |
| `statechart` | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report shortest bug paths for TLA+, and plain-English lemma graphs,... |
| `swarm` | Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and... |
| `tdd-backnotprop` | Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bug has an obvious cheap local test tar... |
| `teach-backnotprop` | Explain a body of work plainly so a person actually understands it. Runs the `how` and `why` skills and weaves what they find into one cl... |
| `technical-writing` | Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rules, Global English syntax. U... |
| `typescript-best-practices` | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| `unslop` | Cut AI tells from any writing. |
| `why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a c... |

### mattpocock (39)

Source: [mattpocock/skills · `skills`](https://github.com/mattpocock/skills/tree/main/skills)

| Skill | Description |
| --- | --- |
| `ask-matt` | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| `claude-handoff` | Hand the current conversation off to a fresh background agent that picks up the work immediately. |
| `code-review` | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's d... |
| `codebase-design` | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportuni... |
| `diagnosing-bugs` | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/thr... |
| `domain-modeling` | Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or e... |
| `ea` | Your executive assistant: hand it anything, it remembers what it learns, and you never manage its context. |
| `git-guardrails-claude-code` | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, branch -D, etc.) before they execute. Use when user... |
| `grill-me` | A relentless interview to sharpen a plan or design. |
| `grill-with-docs` | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. |
| `grilling` | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' t... |
| `handoff` | Compact the current conversation into a handoff document for another agent to pick up. |
| `implement` | Implement a piece of work based on a spec or set of tickets. |
| `implement-spec` | Implement the result of /to-spec and /to-tickets in code. |
| `improve-codebase-architecture` | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. |
| `loop-me` | Grill me about specs for the workflows I want to build, within this workspace. |
| `migrate-to-shoehorn` | Migrate test files from `as` type assertions to @total-typescript/shoehorn. Use when user mentions shoehorn, wants to replace `as` in tes... |
| `perfect-docs` | The target state for a library's documentation site: quick starts, Learn, Guides and Reference, one home per fact, concepts taught in lea... |
| `pr` | Use when writing a PR body. |
| `prototype` | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels rig... |
| `research` | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user want... |
| `retro` | Conduct a retrospective on a coding session. |
| `scaffold-exercises` | Create exercise directory structures with sections, problems, solutions, and explainers that pass linting. Use when user wants to scaffol... |
| `setup-matt-pocock-skills` | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before... |
| `setup-ts-deep-modules` | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, with implementation hidden in subfolders and reachable o... |
| `software-factory` | Shared language for designing a software factory: the tasks it runs and the services it plugs into. |
| `tdd` | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integr... |
| `teach` | Teach the user a new skill or concept, within this workspace. |
| `to-questionnaire` | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| `to-spec` | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've alread... |
| `to-tickets` | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the... |
| `triage` | Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs. |
| `wait-what` | Stop. That last message did not land: re-pitch it. |
| `wayfinder` | Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets on your issue tracker, and resolve t... |
| `wizard` | Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting... |
| `writing-beats` | Writing, exploit; assemble raw material into a journey of beats, grounding each term before a beat leans on it. |
| `writing-for-agents` | Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md. |
| `writing-fragments` | Writing, explore: mine raw fragments, no structure yet. |
| `writing-shape` | Writing, exploit: shape raw material into an article, paragraph by paragraph. |

### emilkowalski (23)

Source: [emilkowalski/skills · `skills`](https://github.com/emilkowalski/skills/tree/main/skills)

| Skill | Description |
| --- | --- |
| `animate` | Build an animation from scratch, making the decisions in the order that determines whether it feels right — should it animate at all, wha... |
| `animate-expo` | Build animations in React Native and Expo, making the decisions in the order that determines whether they feel right — should it animate,... |
| `animation-performance` | Keep web animations inside the frame budget — animate composite-only properties, keep motion off the main thread when the page is busy, a... |
| `animation-vocabulary` | Reverse-lookup glossary that turns a vague description of a web animation or motion effect into its exact term ("the bouncy thing when a... |
| `apple-design` | Apple's approach to interface design and fluid, physical motion, translated for the web. Use when building or reviewing gesture-driven UI... |
| `ask-emil` | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| `ask-sonner` | Guide to Sonner, the React toast library — install and wire up the Toaster, pick the right toast() call, promise and loading toasts, upda... |
| `break-ui` | Try to break a piece of UI by feeding it worst-case data — long names, unbreakable emails, one-letter names, missing fields, huge counts,... |
| `choreograph` | Coordinate several elements that animate together — decide what moves, in what order, how much they overlap, and what stays still — so a... |
| `emil-design-eng` | Emil Kowalski's design-engineering philosophy for UI polish, component design, animation decisions, and the invisible details that make s... |
| `find-animation-opportunities` | Search a codebase or UI for places that don't animate but should, and reject everything that shouldn't. Read-only; it proposes motion wit... |
| `fix-layout-shift` | Find and fix every layout shift in an app — content that jumps when fonts, images, or data arrive, buttons that move right before you cli... |
| `gestures` | Build drag, swipe, and sheet interactions that track the finger 1:1 and stay interruptible. Use when building or fixing anything the user... |
| `improve-animations` | Survey a codebase's animation and motion code as a senior motion advisor, then produce a prioritized audit and self-contained implementat... |
| `interrupt-ui` | Make every animation interruptible — interrupt each one halfway, find the ones that jump, restart, ignore clicks, or block the page, and... |
| `learn-taste` | Turn a session's design corrections into rules, with their why, in DESIGN.md, a project skill, or a lint check. |
| `mobile-native` | Make a web app feel native on a phone — the small CSS and meta-tag fixes that separate "a website in a browser" from something that feels... |
| `pick-ui-library` | Pick the library for a frontend task from a curated list — primitives, toasts, drawers, command menus, OTP, numbers, charts, virtualizati... |
| `prototype-emilkowalski` | Build multiple genuinely different versions of a UI piece you describe, rendered behind a visual picker so you can flip through them live... |
| `remove-animations` | Find the animations an interface doesn't need and remove them — motion on keyboard actions, high-frequency surfaces, functional data, and... |
| `review-animations` | Reviews animation and motion code against a high craft bar derived from Emil Kowalski's design engineering philosophy. Default to flaggin... |
| `ui-research` | Research a UI question before building — open the products, open-source components, and docs that solve it best, measure what they do (st... |
| `write-swift` | How to write modern Swift well — modeling with value types, Swift 6 data-race safety and approachable concurrency (@concurrent, main-acto... |

### heydamir (1)

Source: [heydamir/unslop · `skills/unslop`](https://github.com/heydamir/unslop/tree/main/skills/unslop)

| Skill | Description |
| --- | --- |
| `unslop-heydamir` | Turns vibecoded, AI-looking UI into a designed interface with its own character. Finds a direction from the product itself, then fixes sp... |

### impeccable (1)

Source: [pbakaus/impeccable · `cursor-plugin/skills/impeccable`](https://github.com/pbakaus/impeccable/tree/main/cursor-plugin/skills/impeccable)

| Skill | Description |
| --- | --- |
| `impeccable` | Use when the user wants to design, redesign, shape, critique, audit, polish, simplify, harden, animate, or otherwise improve a frontend i... |

### agent-browser (1)

Source: [vercel-labs/agent-browser · `skills/agent-browser`](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser)

| Skill | Description |
| --- | --- |
| `agent-browser` | Browser automation CLI for AI agents. Use when the user needs to interact with websites, including navigating pages, filling forms, click... |

## Attribution and licenses

Each skill remains the work of its original author and is included under its upstream license. Full license texts are in [`licenses/`](licenses/), and per-source provenance is in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

This repository only packages the skills; it does not modify their behavior beyond the collision renames, cross-reference updates, and the `agent-browser` visibility flag noted above.
