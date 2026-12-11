# Game code map and four developer rooms

`main.py` launches the package; `crypt_rush.py` remains a compatibility entry
point. The four feature rooms and their role instructions are indexed in
[`rooms/README.md`](rooms/README.md). Shared runtime code stays in `game/` root
and should be changed by agreement.

```text
game/
  rooms/
    role1_onnillou_meta/       # menus, meta progression, unlock definitions
    role2_justin_skills/       # in-run skills, level-ups, super kills
    role3_patrick_world/       # enemies, bosses, round twists, modes
    role4_marjhun_integration/ # integration, mobile, UI, builds
  shared.py                    # shared constants, save handling, draw helpers
  entities.py                  # player/projectile/gem structures
  art.py, audio.py             # generated art and synthesized audio
```

Each room contains its role brief and `SYSTEM_PROMPT.md`; see
[`rooms/README.md`](rooms/README.md) for links and file ownership.

## Ownership rules

| Developer | Primary room/path |
| --- | --- |
| Onnillou ? Meta/menu | `game/rooms/role1_onnillou_meta/` |
| Justin ? Skills | `game/rooms/role2_justin_skills/` |
| Patrick ? Enemies/bosses/modes | `game/rooms/role3_patrick_world/` |
| Marjhun ? Integration/mobile | `game/rooms/role4_marjhun_integration/`, `android/`, `buildozer.spec` |

One owner edits a room by default. Coordinate first if a feature crosses rooms.
Shared files (`game/shared.py`, `game/entities.py`, `game/art.py`, `game/audio.py`,
`game/__init__.py`) are interfaces: agree on the change in a GitHub issue and
assign one person to make it. Feature code belongs in its owner's room, not in
the package composer.

## Team workflow

1. Create one issue per player-facing feature/bug with owner, acceptance criteria,
   affected paths, and a test plan.
2. Branch from current `main` (`feature/short-name` or `fix/short-name`). No
   direct commits to `main`; keep each branch focused on one feature.
3. Open a PR with behavior notes and visual evidence where relevant. Another
   developer reviews; Marjhun checks integration and Android impact.
4. Agree on shared interfaces/save data before implementation.
5. Merge small, playable changes regularly; test the changed flow and a complete
   run before building a release APK.

## Checks

```powershell
py -3.13 -m compileall -q game main.py crypt_rush.py
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
py -3.13 -c "from game import Game; g=Game(); g.step(1/60); print(g.state)"
```
