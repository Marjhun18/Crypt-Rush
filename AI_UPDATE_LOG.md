# AI Update Log

Every AI that changes project code, content, documentation, tests, or build
configuration must read this file first and append a dated entry in the same
work session. Record what actually changed and what was actually tested; never
claim a build, test, device check, or skill review that did not happen.

## Entry format

```text
### YYYY-MM-DD — short update title
- Room/owner: ...
- Changed: `path/file.py` — concise description
- Validation: exact checks run and result, or `not run` with reason
- Follow-up: unresolved issue or `none`
```

Keep entries append-only. Do not delete or rewrite earlier entries; add a
correction entry if something needs correcting. Do not log routine reads,
questions, or planning-only replies when no files changed.

### 2026-12-11 — Room 3 claim recorded locally
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/CLAIM_STATUS.md` — recorded the claim on `role3/room-claim`; publishing now.
- Validation: fetched `origin` and confirmed the shared room 3 status was OPEN. No tests run; no feature code changed.
- Follow-up: none; claim publication is in progress before feature work.

### 2026-12-11 — Room 3 claim published
- Room/owner: Room 3 / Patrick Paton-og.
- Changed: `game/rooms/role3_patrick_world/CLAIM_STATUS.md` — marked the claim published after pushing `role3/room-claim` to `origin`.
- Validation: push succeeded and the branch tracks `origin/role3/room-claim`. No tests run; no feature code changed.
- Follow-up: none.

## 2026-12-11 — Project handoff baseline (retrospective)
- Room/owner: Integration / shared project baseline.
- Changed: Modular game package, four owner rooms, role briefs, shared contract,
  Android build staging, and skill-consultation notes were organized before
  this log existed. The standalone `SKILLS_TO_CONSULT_ALL_ROLES.txt` was split
  into the shared contract and role briefs, then removed.
- Validation: Python compile check and headless startup/one-frame smoke test
  passed after the room-package imports were aligned. The Android APK has not
  been revalidated on a device after this refactor.
- Follow-up: Android portrait/letterboxing, joystick visual behavior, and
  reported low frame rate remain open device-testing issues.

## 2026-12-11 — Room system prompts and update logging
- Room/owner: All four rooms / integration.
- Changed: Added a dedicated `SYSTEM_PROMPT.md` to each developer room, linked
  them from the room index and role briefs, and established this append-only
  update log in the shared contract.
- Validation: Prompt paths, role-to-room mapping, and relative context links
  checked against the repository layout.
- Follow-up: Team should review the prompts and confirm role names/ownership
  before the first shared GitHub push.

## 2026-12-11 ? Per-room AI prompts and update-log workflow
- Room/owner: All rooms / integration.
- Changed: Added `SYSTEM_PROMPT.md` to each owner room; prompts require reading
  project context and the log, truthful skill verification, addressing the user
  as Master, and asking for the next idea after onboarding when no task is given.
  Added role-brief links to the prompts and log rule to the shared contract.
  Updated room indexes and used import-safe `roleN_...` directory names.
- Validation: `py -3.13 -m compileall -q game main.py crypt_rush.py` passed; headless `Game()` initialization and one-frame smoke check passed after room rename.
- Follow-up: Team should review and adopt the prompts before shared work.

## 2026-12-11 - Room-claim onboarding and role-specific suggestions
- Room/owner: All four rooms / integration.
- Changed: Updated each room system prompt so a first-clone user claims `I own room N` before onboarding; after the matching claim, the AI reads the listed context and responds with verified-reading status, role-specific feature ideas, and a question for Master's preference/own idea.
- Validation: Checked room numbers and suggestions against each room's role brief and the shared project context; verified each prompt path exists.
- Follow-up: Team should use the exact room-claim phrase when opening a fresh clone.

## 2026-12-11 - Room claim instructions in room index
- Room/owner: Integration / shared onboarding.
- Changed: Added the exact `I own room 1` through `I own room 4` claim phrases to `game/rooms/README.md`.
- Validation: Confirmed the index links to all four numbered room prompts and role briefs.
- Follow-up: None.

## 2026-12-11 - Claimed-room locks and emergency assist
- Room/owner: All four rooms / integration.
- Changed: Added per-room `CLAIM_STATUS.md` files and `ROOM_CLAIMS.md`; prompts now require room claim, published lock check, exact `ROOM N CLAIMED ?` first line, and explicit `assist room N` emergency workflow.
- Validation: Pending prompt/claim-status checks.
- Follow-up: Claim visibility depends on publishing/fetching the shared Git remote; this local checkout currently has no remote configured.

## 2026-12-11 - Claim-status validation and room index
- Room/owner: All rooms / integration.
- Changed: Indexed each room's claim-status file and documented shared-lock visibility, release, and emergency assist in `game/rooms/README.md`.
- Validation: Verified all four room directories contain a status file, role brief, and system prompt; checked claim phrase and response header per room.
- Follow-up: Current checkout has no Git remote, so claims remain local until the shared remote is configured and the lock commit is published.
