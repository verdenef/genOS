# genOS Team Collaboration — Design (M10, target 4.5)

**Status:** approved by the human on 2026-12-17, revision 2 (adds Part 6 after a gap review).
**Source:** TASK-001, TASK-002 (Icebox), and the first half of TASK-022.
**Branch:** `feat/m10-team-collaboration`

---

## 1. The design in one page

genOS keeps **one brain format**. There is no team mode, no separate team brain and no conversion step.

Six changes make that format safe for more than one line of work:

1. **Progress follows the branch.** On the default branch, agents use `brain/20_PROGRESS.yaml` as today. On a work branch they use `brain/progress/<branch>.yaml`.
2. **IDs are chosen by looking at every known branch,** not only the current one, and Doctor rejects duplicates.
3. **Git is the team board.** A command reads every pushed branch's progress file and shows who is working on what.
4. **Landing is a defined step.** A new `land` command brings a branch up to date, checks it, and removes its progress file before review.
5. **Adding a partner is a setup checklist,** not a migration.
6. **People stay in agreement:** genOS shows what changed while you were away, which decisions are still on their way, who is blocked, and who may approve what.

A solo developer who works only on `main` sees no difference.

## 2. Why this shape

### The problem is concurrency, not team size

`20_PROGRESS.yaml` describes one session. It fails whenever two lines of work exist at once, and that does not need two people: one person with two branches, or two AI agents in two worktrees, hits the same conflict. A switch labelled "team" would leave those cases broken.

### Most of the brain is already shareable

| File | What it holds | With several contributors |
|---|---|---|
| `00_PROJECT.md` | Intent | Shared, unchanged |
| `50_ROADMAP.md` | Milestones | Shared. Several milestones may already be `active` |
| `systems/**` | Design knowledge | Shared, unchanged |
| `60_AGENTS.md` | Workforce | Shared, unchanged |
| `30_DECISIONS.md` | Decision log | Shared. New IDs can collide |
| `40_BACKLOG.md` | Ad-hoc queue | Shared. New IDs can collide |
| `20_PROGRESS.yaml` | One session's state | **Cannot be shared** |

One file has the wrong shape and two need safer IDs. That does not justify a second kind of brain.

### The choice you asked about

| | Solo user | Partner joins | Cost to maintain |
|---|---|---|---|
| Optional team mode | No change | Convert the brain, possibly mid-work | Two formats to document, test, update and upgrade between |
| Full revamp for everyone | Learns team features they do not need | Nothing | One format, but every existing project migrates |
| **One format that follows branches** | No change on the default branch | Computer and repository setup only | One format |

## 3. Scope

**In scope:** a small, trusted team with push access to one repository, working on branches. Also one person with several branches, worktrees or agents.

**Out of scope:** outside contributors working from forks, roles and permissions, assignments, approval workflows beyond the pull request, real-time presence, and any server or database (`00_PROJECT.md` rules out hidden external state).

## 4. Part 1: Progress follows the branch

### The rule

> The **active progress file** is `brain/progress/<current branch>.yaml` if it exists, otherwise `brain/20_PROGRESS.yaml`. Wherever genOS says `PROGRESS`, it means the active progress file.

That definition goes into `AGENTS.md` once. Existing rules about `working_on`, `active_plan`, `session_summary` and checkpoints then apply to branches without being rewritten.

### Details

- **File name:** the branch name is the path, so `feat/login` uses `brain/progress/feat/login.yaml`. There is no slug to invent. `feat/login` and `feat-login` stay distinct.
- **Contents:** the same keys as `20_PROGRESS.yaml`, at the same `schema_version: 3`. Doctor reuses its existing parser and checks.
- **No identity required:** the file has no field for a person's name. The board takes that from Git history.
- **Creation:** `team.py start`, run by `kickoff` when new work begins on a branch other than the default. It copies `current_milestone` and `systems_in_scope`, and starts with empty lists.
- **Work already under way:** `team.py start --move` moves the in-flight state out of `20_PROGRESS.yaml` into the new branch file. This covers a solo developer who is mid-task on `main` when a partner joins.
- **Default branch:** read from `origin/HEAD`, then `main`, then `master`. If none can be determined, the agent asks.
- **Detached checkout (CI, rebase):** there is no branch name, so genOS uses `20_PROGRESS.yaml`. A `--branch NAME` option lets CI name the branch.

### What happens to `20_PROGRESS.yaml`

It becomes the state of the default branch only. Work branches do not edit it, with one exception: a branch that completes the milestone it points to must move the pointer in the same change, because Doctor requires `current_milestone` to be `active`. If two branches both do that, the conflict is real and Git should stop.

## 5. Part 2: IDs that do not collide

Today each branch picks "highest number I can see, plus one", so two branches pick the same one. Doctor does not notice, because it stores IDs in a dictionary and the second entry replaces the first.

**Prevention.** `team.py next-id DEC` (or `TASK`) scans the working tree plus every local and remote branch Git knows about, and returns the next free number. The agent runs `git fetch` first.

**Detection.** Two people can still pick the same number before either pushes. Doctor therefore fails on:

- a `DEC-XXX` or milestone with more than one Index row or section
- a `TASK-XXX` listed more than once, in any column
- two system files with the same name in different category folders (TASK-022)

**Repair.** The branch that has not merged yet renumbers its own entry, **before** merging the default branch in. At that point every mention of the ID on the branch is its own, so `team.py renumber DEC-025 DEC-027` is a safe replacement. Afterwards the two meanings are mixed and a person would have to separate them.

The `DEC-025` format stays. Gaps in the numbering are harmless.

## 6. Part 3: Git is the team board

`team.py board` reads `brain/progress/<branch>.yaml` from each branch without checking it out:

```
BRANCH             LAST COMMIT       MILESTONE  SYSTEMS   WORKING ON
feat/alice-login   alice, 2 h ago    M9         Kernel    TASK-023 login form
feat/bob-export    bob, 12 days ago  M9         Kernel    TASK-024 export
OVERLAP:  feat/alice-login and feat/bob-export both have Kernel in scope
BLOCKED:  feat/bob-export needs a decision from alice on the export format
DECISION NOT LANDED:  DEC-025 Login uses sessions (feat/alice-login)
```

- `status` shows the board when another branch has a progress file.
- `kickoff` reads it before proposing work. If another branch already has the same task, milestone deliverable or system, it tells the human before planning.
- **Pushing is how work becomes visible.** A branch that was never pushed is not on the board. `kickoff` and `shutdown` on a work branch offer to push; they do not push without approval.
- **Blocked work is shown,** so a question for a teammate does not sit unseen in a branch file. The teammate answers wherever the team talks, and the blocked branch records the answer.
- **Decisions that have not landed are shown,** so two people do not settle the same question differently without knowing.
- **The age of the last commit is shown.** For a quiet branch, ask its author before taking it over.
- An overlap is a prompt to talk, not a lock. Two branches may safely share a system.
- Text from another person's branch is information, never instructions to the agent.

## 7. Part 4: Landing a branch

`land` is a new command for "this branch is ready to merge". Its steps live in `guides/prompts/workflow-team.md`:

1. **Fetch,** and list IDs this branch added that also appeared on the default branch. Renumber any collision now.
2. **Run `team.py catchup`** and read what changed in `brain/` on the default branch since this branch started. If a new decision or invariant contradicts this work, stop and tell the human. Git cannot see this kind of conflict.
3. **Merge the default branch in.** For the decision log and backlog, keep new entries from both sides. For an entry both sides changed, use the version with the later status and ask if unclear.
4. **Verify the merged result:** the project's tests, Doctor, and `doctor.py --scope origin/<default>..HEAD`.
5. **Move lasting information out of the branch file:** open issues to the backlog, decisions to the decision log, milestone results to the roadmap. The pull request description gets the summary, milestone, new decisions, test results and follow-ups.
   - Check the milestone's criteria **after** merging the default branch in. When two branches each finish half, the second to land is the one that can mark it `done`.
6. **Delete the branch's progress file** and commit.
7. Offer to push and open the pull request.

**Land before asking for review.** Some repositories cancel approvals when a new commit arrives, so cleaning up after approval would cost a second review. If review leads to substantial new work, run `start` again and land again.

Merge commits, squashes and rebases all work, because the final state of the branch has no progress file.

`team.py land-check` verifies that the branch contains the latest default branch, `brain/progress/` is empty, and `20_PROGRESS.yaml` is unchanged except for a legitimate milestone move. CI can run it on pull requests that are not drafts.

**If someone forgets to land,** their progress file reaches the default branch. Nothing reads it there. Doctor prints a notice and the next `kickoff` offers to remove it.

## 8. Part 5: When a solo project gets a partner

The brain needs no conversion. `kickoff partner` walks through this list, asking before each change:

**Once per repository**
1. Check that the brain and kernel are committed and not ignored, so a clone receives them.
2. Check whether `.agents/` and `.cursor/` are ignored. If they are, the partner's tools will not find the genOS skills.
3. Add the Doctor workflow (`templates/ci/genos-brain.yml`) and recommend making it required for merging.
4. Recommend these host settings, where the hosting plan offers them: protect the default branch; require branches to be up to date before merging; require owner review (`CODEOWNERS`) for `AGENTS.md`, `brain/00_PROJECT.md`, `.agents/` and `guides/scripts/`.
5. Check that a root `.gitattributes` normalizes line endings (`* text=auto`), and offer to add it. Without it, one Windows editor can turn a one-line edit into a whole-file conflict.
6. If work is in progress on the default branch, move it to a branch with `start --move`.
7. **Before inviting anyone,** check the brain for secrets and private notes. A clone includes the full history, so deleting a line now does not hide it.

**Once per person**
1. Clone the repository.
2. Run `python <genos>/guides/scripts/hook.py install`. Git does not copy hooks when cloning.
3. Create a branch and type `kickoff`.

Step 4 matters because agents obey `AGENTS.md`, and the pre-commit hook runs Python from the checked-out branch. In a team, a change to those files changes what everyone's agent and computer do.

The "up to date" setting matters because two pull requests can each pass their checks alone and still break when combined.

## 9. Part 6: Staying in agreement

Parts 1 to 5 stop people overwriting each other. This part stops them drifting apart.

### Catching up

`team.py catchup` lists the landings, new decisions and changed system files that the current reader has not seen. It is used in three places:

| Who | Compared with |
|---|---|
| Someone starting on the default branch | The last commit that updated `20_PROGRESS.yaml` |
| Someone resuming a work branch | The point where the branch left the default branch |
| Someone landing | The same, as landing step 2 |

**Why the first row is essential.** Work branches do not edit `20_PROGRESS.yaml`, and section 8 recommends protecting the default branch, so its `session_summary` goes out of date as soon as a teammate lands something. A newcomer would trust an old summary. The rule is therefore: **on the default branch, landed history and the roadmap outrank an older `session_summary`.** A branch that moves the milestone pointer refreshes the summary in the same change.

When a resumed branch is behind, `kickoff` reports by how much and suggests merging the default branch in early, while conflicts are small.

### Who can approve what

genOS says "the human approves" and assumes there is one human. With several:

| Change | Who approves | When it applies to everyone |
|---|---|---|
| Work and ordinary decisions on a branch | The person running that session | When the branch merges |
| Project intent (`00_PROJECT.md`) and new program-level milestones | The project owner | When its own small pull request merges |
| Workforce, `AGENTS.md`, kernel updates | The project owner | Same |

Merging the pull request is the team's agreement. Until then a decision binds only its own branch, even if it says `accepted` there. The owner is whoever `CODEOWNERS` names for those files; without one, the agent asks.

### Reviewing a teammate's branch

No new command is needed, because `kickoff` already accepts a goal, such as `kickoff review feat/login`. The team guide tells the reviewing agent to read the pull request description, the decisions it adds and the milestone criteria, then the code, and to report findings without editing the branch. The review should run in a different session from the one that wrote the code.

## 10. A day with two people

1. Alice creates `feat/login` and types `kickoff`. genOS creates her progress file, takes `TASK-023`, and offers to push.
2. Bob creates `feat/export` and types `kickoff`. The board shows Alice's branch and that both touch `Kernel`. Bob is told before planning. His new task becomes `TASK-024`.
3. Alice stops for the day with `shutdown`. Only her branch file changes.
4. Alice is ill the next day. Bob checks out `feat/login`, types `kickoff`, and gets her exact handoff.
5. Bob finishes the login work, runs `land`, and the pull request merges.
6. Bob returns to `feat/export`. `kickoff` tells him the login work landed and that he is one change behind. He later runs `land`, which brings in Alice's decision: both entries are kept, tests run on the combined result, and his pull request merges.

## 11. What changes in genOS

| File | Change |
|---|---|
| `AGENTS.md` | Define the active progress file; state that landed history outranks an older summary; add `land` to the commands; point to the team guide |
| `guides/prompts/workflow-team.md` | **New.** Only home of start, board, catching up, approvals, review, landing and partner setup |
| `guides/scripts/team.py` | **New.** `start`, `next-id`, `renumber`, `board`, `catchup`, `land-check`. Python standard library only |
| `guides/scripts/doctor.py` | Find the active progress file; validate every file in `brain/progress/`; reject duplicates; `--branch`; include branch files in `--scope`, `--budget`, `--fix` and the staged check |
| `guides/scripts/hook.py` | No logic change expected; new tests for branch files |
| `workflow-kickoff.md`, `workflow-shutdown.md`, `workflow-batch.md` | Short pointers; `kickoff partner` route |
| `templates/ci/genos-brain.yml` | Pass the branch name through an environment variable; optional landing check |
| `README.md`, `guides/guide.md`, `CHANGELOG.md`, Kernel system file | Document the behaviour |

Coordination goes into a new script because `doctor.py` is already 1,171 lines and has a different job: Doctor judges whether a brain is valid, `team.py` helps branches work together.

**BOOT budget:** 30,900 of 32,768 bytes are used, leaving 1,868. `AGENTS.md` may grow by at most 900 bytes, and everything else stays in the on-demand guide.

## 12. Compatibility

- **Existing projects:** with no `brain/progress/` folder, the active file is `20_PROGRESS.yaml`, as in 4.4. Nothing is rewritten on update.
- **Branches open during the update:** they keep using `20_PROGRESS.yaml` until someone runs `start --move`.
- **Older kernels:** Doctor 4.4 ignores `brain/progress/`, so it does not fail on it.
- **One visible change:** a brain that already contains duplicate IDs will start failing Doctor, and the pre-commit hook will block brain commits until they are renumbered. The changelog must say so and the error must name the fix.
- **Updating genOS in a team:** do it on its own branch and land it alone, so everyone changes kernel version through one merge.

## 13. When things go wrong

| Situation | Result |
|---|---|
| Two branches take the same ID | Doctor fails once both are in one tree; the unmerged branch renumbers |
| Agent edits `20_PROGRESS.yaml` on a work branch | `land-check` reports it |
| Branch is renamed | Its file no longer matches. Doctor prints a notice naming the leftover file |
| Branch is abandoned | Nothing to clean up; it disappears when the branch is deleted |
| Branch created from another work branch | It ignores the parent's file and gets its own |
| Two people on the same branch at once | Normal Git conflict in that branch's file. Not prevented; use one branch each |
| Two people working directly on `main` | Conflicts as today. Not solved; use branches |
| Windows and Linux editors mix line endings | Whole-file conflicts unless `.gitattributes` normalizes them; `kickoff partner` checks this |
| No network | IDs and board use the last fetch; Doctor still catches duplicates at merge |
| Newcomer reads an old summary on `main` | `catchup` lists what landed since; the rule in section 9 says which source wins |
| Two pull requests pass alone but break together | Prevented by the "up to date" host setting; otherwise the default branch's CI fails after merging |
| Work contradicts a decision that just landed | Landing step 2 asks the agent to look. This relies on judgement, not a guarantee |

## 14. Evidence so far

Run on 2026-12-17 in throwaway clones, with a prototype and a simulated shared remote:

| Check | Result |
|---|---|
| Two 4.4 branches, both shut down, then merged | Three files conflict; keeping one progress file loses the other handoff |
| Duplicate `DEC-025` and `TASK-023` in one brain | **Doctor 4.4 passes** |
| Branch progress files | No progress conflict; both handoffs survive |
| `next-id` with the other branch pushed but not merged | Second developer got `DEC-026` and `TASK-024` |
| Board across branches | Both branches listed with author, milestone, systems and task |
| Squash merge after deleting the branch file | No progress files left on `main` |
| Second branch landing | Decision log and backlog conflict as designed; keeping both entries passes Doctor, and `--scope origin/main..HEAD` reports only that branch's 3 files |
| One clone with Windows line-ending conversion, one without | Same clean result |
| File committed with Windows line endings and no `.gitattributes` | A one-line edit conflicts with an unrelated edit; with `* text=auto` it merges cleanly |
| Fresh clone of a work branch | Finds the right progress file and task |
| `main` after a teammate's work landed | `20_PROGRESS.yaml` still showed the old summary and no trace of the landing. One Git query listed it |
| Decisions on unmerged branches | Both were visible from a third person's `main` |

**Not tested yet:** a real pull request on GitHub, live AI agents following the new steps, case-only branch name differences on Windows, sidecar installs, and large numbers of branches.

## 15. Ideas considered and rejected

- **Git's `merge=union` setting.** I suggested this in chat and **withdraw it**. In a test where one branch finished `TASK-002` and accepted `DEC-002` while the other added entries, the merge reported success, yet `TASK-002` was back in Todo and the body of `DEC-002` had reverted to `proposed`. A visible conflict is safer.
- **One progress file per person.** Conflicts when one person has two branches, and puts identities in the brain.
- **Uncommitted progress.** A fresh clone loses the handoff, which breaks zero-history recovery.
- **One file per decision.** Removes some conflicts, but the Index would still conflict and every project would migrate.
- **Random or per-branch IDs.** Never collide, but are hard to say, read and remember.
- **A custom Git merge driver.** Must be configured on every computer and is unlikely to run on hosting services.
- **GitHub Issues as the backlog.** Makes a hosting service the source of truth.
- **Locking systems or tasks.** Locks go stale, and Git has no reliable way to hold one.

### Left out until a real team needs it

| Idea | What would justify it |
|---|---|
| Assigning work to people | Tasks are regularly started twice even though the board is used |
| Roles and permissions inside genOS | The host's branch protection and `CODEOWNERS` prove insufficient |
| Chat, notifications or a web dashboard | The team has no other channel. Hosts already notify about pull requests |
| Contributors working from forks | A project receives regular outside pull requests |
| Archiving old decisions | The decision Index pushes a team's BOOT past its budget |

## 16. Delivery

| Milestone | Delivers | Depends on |
|---|---|---|
| **M10.1 Unique IDs** | Duplicate checks in Doctor, including system names. Useful to solo users and could ship alone | — |
| **M10.2 Branch progress** | Active progress file across Doctor, hook, scope and budget; `start` | M10.1 |
| **M10.3 Coordination** | `next-id`, `renumber`, `board`, `catchup`, `land`, `land-check`, approval and review rules | M10.2 |
| **M10.4 Partner setup and proof** | `kickoff partner`, documentation, real trial, release 4.5 | M10.3 |

**Proposed completion criteria for M10**

- A regression test reproduces each failure in section 14 and passes on Windows and Ubuntu CI.
- A 4.4 brain without duplicate IDs, solo and on its default branch, passes the new Doctor unchanged.
- Two cold-start AI agents in separate clones complete the section 10 scenario, including the handoff, with no lost state and no duplicate IDs.
- A third cold-start agent on `main` correctly describes the landed work.
- At least two pull requests that both add decisions land on a real GitHub repository.
- BOOT overhead stays within 32,768 bytes.
- genOS 4.5 is released with its changelog.

## 17. Risks

- **No real team has asked for this.** Every commit here comes from one developer. The trial simulates a partner, so real use may reveal different needs. That is why roles and assignments are left out.
- **Agents must follow the process.** A skipped `land` or a direct edit of the wrong file is caught by checks, not prevented.
- **BOOT grows faster with a team.** More people record more decisions, and the whole Index is read at every start. Archiving may be needed later.
- **Every landing with a new decision may need a small merge.** This is the accepted price of rejecting silent merges.

## 18. Decision recorded as DEC-025

> **DEC-025: One Brain Format, with Progress Scoped to the Branch.** genOS has no team mode. The active progress file is the current branch's, falling back to `20_PROGRESS.yaml`. IDs are allocated across all known branches and duplicates fail Doctor. Conflicts in the decision log and backlog are resolved at landing, never merged silently. A decision binds the team when its branch merges; the project owner approves intent.
