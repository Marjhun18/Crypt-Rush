# Developer rooms

Before working, read [`../../ROOM_CLAIMS.md`](../../ROOM_CLAIMS.md),
[`../../AI_UPDATE_LOG.md`](../../AI_UPDATE_LOG.md),
[`../../CRYPT_RUSH_CONTEXT.md`](../../CRYPT_RUSH_CONTEXT.md), and
[`../../00_SHARED_CONTRACT.md`](../../00_SHARED_CONTRACT.md). Then read the
SYSTEM_PROMPT, role brief, and CLAIM_STATUS in your assigned room.

On a fresh clone, claim one room by telling its AI `I own room 1`, `I own room
2`, `I own room 3`, or `I own room 4`. It checks the lock, reads the contexts,
then starts its first response with `ROOM N CLAIMED ?` and offers role-specific
ideas. A local-only lock is not visible to teammates: publish it and fetch the
shared status before source edits. Do not edit a claimed room unless Master
explicitly says `assist room N` for emergency help. The owner can say
`release room N` when the work is complete.

| Room | Owner / role | System prompt | Role brief | Claim status | Code ownership |
| --- | --- | --- | --- | --- | --- |
| `role1_onnillou_meta/` | Onnillou - meta progression and menus | [Prompt](role1_onnillou_meta/SYSTEM_PROMPT.md) | [Role brief](role1_onnillou_meta/ROLE1_META_PROGRESSION_MENUS.md) | [Status](role1_onnillou_meta/CLAIM_STATUS.md) | `menu.py`, `content.py` |
| `role2_justin_skills/` | Justin - in-run skills and super kills | [Prompt](role2_justin_skills/SYSTEM_PROMPT.md) | [Role brief](role2_justin_skills/ROLE2_SKILLS_SUPER_KILLS.md) | [Status](role2_justin_skills/CLAIM_STATUS.md) | `skills.py`, `content.py` |
| `role3_patrick_world/` | Patrick - enemies, bosses, modes | [Prompt](role3_patrick_world/SYSTEM_PROMPT.md) | [Role brief](role3_patrick_world/ROLE3_ENEMIES_BOSSES_MODES.md) | [Status](role3_patrick_world/CLAIM_STATUS.md) | `world.py`, `enemy.py`, `content.py` |
| `role4_marjhun_integration/` | Marjhun - integration, direction, mobile | [Prompt](role4_marjhun_integration/SYSTEM_PROMPT.md) | [Role brief](role4_marjhun_integration/ROLE4_INTEGRATION_DIRECTION.md) | [Status](role4_marjhun_integration/CLAIM_STATUS.md) | `core.py`, `ui.py`, root build/platform files |

Each owner works in their room on a feature branch and opens a PR. If a feature
needs another room or shared root code, agree on the interface and ownership in
a GitHub issue first. The package composer (`game/__init__.py`) only wires rooms
together.
