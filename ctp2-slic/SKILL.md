---
name: ctp2-slic
description: Reference guide and engineering rules for CTP2 SLIC scripting (Scenarios/mom and donor mods LotR, Cradle, Ages of Man). Use when writing, debugging, or refactoring .slc scripts, mod_* callbacks, event handlers, or SLIC-backed goods/hero/Abyss mechanics.
---

# CTP2 SLIC Engineering Skill

Authoritative reference: `H:\Program Files(x86)\Activision\Call To Power 2\Scenarios\mom\docs\SLIC_GUIDE.md`

## Non-Negotiable Rules

1. **Pure ASCII only** in all `.slc` files (even comments). Always run `C:\Users\user\py310\Scripts\python.exe tools\ctpedit.py sync-check` (runs `tools\test_mom_slic.py` + `tools\validate_scenario.py`, including Gates 30–33) after edits.
2. **Pure `mod_Unit*` queries:** `mod_UnitAttack`, `mod_UnitDefense`, and `mod_UnitRangedAttack` run during combat previews — never mutate state, debit mana, increment wins, or recurse into stat getters inside them, and never boost a channel whose `suppliedBase <= 0`. Keep bonuses capped.
3. **Two-phase AI raid orders:** Never issue blind remote `Battle` right after `MovePathOrder`. Queue `(army, target)` on spawn, then run `ClearOrders -> GroupOrder -> MovePathOrder` on the raider AI's `BeginTurn` and `Battle` only after arrival/adjacency.
4. **Anchored guardians & disjoint types:** Guard/anchor stationary Wardens/Portals with `ClearOrders(unit)` (or `CRASLH_immobileunits` `pre` handlers) and never reuse stationary guardian unit types (`UNIT_MINOTAUR_WARRIOR`) for mobile raiders. Validate spawns on land (`IsWater(loc) == 0`).
5. **Confirm-alive lifecycle & killer attribution:** Track `UNSPAWNED -> SPAWN_REQUESTED -> CONFIRMED_ALIVE -> CONFIRMED_DEFEATED -> RESOLVED` for Wardens and the Dark Queen; never count a failed spawn as a kill, and attribute victory to the slayer (`MomDarkQueenSlayer` via `KillUnit`), not `g.player`.
6. **In-place Hero promotion:** Use `SetVeteran(hero)` / `UnsetVeteran(hero)` (idempotent — avoid `ToggleVeteran` which flips state) + `MomHeroWins[slot]` via `VictoryMoveOrder` (deduped); avoid `KillUnit` + `CreateUnit` which drops HP/items/orders.
7. **Same-version save reload:** Run `/reloadslic` in chat (`'`) when testing `.slc` changes against an existing `CTP0072` save.
8. **Unit-handle & plane-aware tracking:** Track `unit_t` handles (checking `.valid`) instead of `(x, y)`-only arrays so curses, blessings, and guardians never collide across Arcanus/Abyss planes.
9. **Strategic goods split:** Gate buildability natively with `NeedsCityGoodAnyCity` in `Units.txt`/`buildings.txt` (kept in sync with `Scenarios\mom\momjr_csv\goods.csv`), and use SLIC `HasGood(loc)` only for dynamic modifiers.
10. **SLIC `&&` does not short-circuit:** Never write `if (IsPlayerAlive(p) && PlayerHasWonder(p, ...))` — always nest `if (IsPlayerAlive(p)) { if (PlayerHasWonder(p, ...)) ... }` so absent players (`g_player[p] == NULL`) never trigger `Referenced player is not in the game`.
