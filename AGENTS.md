# CRYPT RUSH agent onboarding

This repository uses `game/rooms/` for exclusive developer ownership. Users
do not need to open a room prompt manually; select it from the room number they
claim.

## First interaction after clone

1. Address the user as **Master**. Do not ask them to open a `SYSTEM_PROMPT.md`.
2. Wait for `I own room 1`, `I own room 2`, `I own room 3`, or `I own room 4`
   (parentheses around the number are also accepted). If no room is claimed, ask
   which of rooms 1-4 they own and do not begin project-context review or edits.
3. Select the matching room automatically:
   - Room 1: `game/rooms/role1_onnillou_meta/`
   - Room 2: `game/rooms/role2_justin_skills/`
   - Room 3: `game/rooms/role3_patrick_world/`
   - Room 4: `game/rooms/role4_marjhun_integration/`
4. Read that room's `SYSTEM_PROMPT.md`, role brief, and `CLAIM_STATUS.md`, plus
   root `AI_UPDATE_LOG.md`, `ROOM_CLAIMS.md`, `CRYPT_RUSH_CONTEXT.md`, and
   `00_SHARED_CONTRACT.md`. Follow the selected room prompt's ownership and
   skill-verification rules. Never claim to have read a file/skill unless you
   actually read it.
5. Check and update the room claim record according to `ROOM_CLAIMS.md` before
   room work. A local lock is not shared; fetch/publish the lock before feature
   edits. Do not edit a claimed room unless Master explicitly says
   `assist room N` for emergency help.
6. After onboarding, begin the first response with exactly `ROOM N CLAIMED ✅`,
   state the current claim visibility, report the context actually read, offer
   ideas from the selected room prompt, and ask what Master wants to pursue.
   For an emergency assist, use the assistant response format in the target
   room's prompt and keep its owner unchanged.

## Ongoing work

- Respect the ownership boundaries in the selected room prompt.
- Before finishing any code, content, documentation, tests, or build changes,
  append a truthful dated entry to `AI_UPDATE_LOG.md` with paths, validation,
  and follow-ups.
- Do not commit, push, or claim device/build verification unless requested and
  actually completed.

## AI-only Git synchronization

These steps apply to AI agents only; the user need not run routine Git commands.

- Before beginning each project update, run `git pull --rebase origin main` and inspect the result. If local changes block the pull, preserve them; do not reset, overwrite, or discard user work. Resolve safely or stop and report a blocker requiring human judgment.
- After completing and validating an update, append a truthful entry to `AI_UPDATE_LOG.md`, inspect the staged diff, commit only files related to this update, and push to `origin main` without asking for routine approval.
- If the push is rejected because the remote advanced, pull/rebase, revalidate, and retry. Never force-push. Report the commit and whether it was published.
- These rules do not override room ownership or explicit boundaries on what files the AI may edit.