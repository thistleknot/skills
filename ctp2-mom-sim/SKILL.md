---
name: ctp2-mom-sim
description: Run headless Logging-SDL (ctp2-log.exe) class-balance simulations and scenario/SLIC validation gates for Scenarios/mom, inspect civ3log000.txt for SLIC errors/Asserts/city progression, and iterate balance revisions. Use whenever units, advances, governments, spells, or Abyss SLIC scripts change, or when asked to balance-test or simulate Scenarios/mom.
---

# CTP2 MoM Logging-SDL Simulation Skill

Use this workflow after any change to `Units.txt`, `Advance.txt`, `govern.txt`, `UnitBuildLists.txt`, `risks.txt`, `mom_magic.slc`, `mom_spells.slc`, or `mom_abyss_*.slc`.

## Prerequisites

1. **Logging binary (`ctp2-log.exe`):** Built from `H:\Games\civctp2-test-agg` using `Logging-SDL|Win32` (`.tmp\build_test_agg_logging.cmd`) and installed to `ctp2_program\ctp\ctp2-log.exe`. `Logging-SDL` logs `Assert` / `DPRINTF` to `ctp2_program\ctp\logs\civ3log000.txt` without Debug leak-reporter slowdown or modal assertion popups.
2. **No lingering game processes:** Always kill stray `ctp2*.exe` before and after runs:
   ```powershell
   Get-Process ctp2* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
   ```
3. **Never edit `ctp2_program\ctp\userprofile.txt` for headless runs.** Use `UIWALK_EXE=ctp2-log.exe`, `UIWALK_ALLOW_SIZE_MISMATCH=1`, and `uiwalk.NO_HOOK = True` (`PrintWindow` capture).

## Step 1: Static Gates & Balance Audit

Run before every live simulation:

```powershell
C:\Users\user\py310\Scripts\python.exe tools\test_mom_slic.py
C:\Users\user\py310\Scripts\python.exe tools\validate_scenario.py --scenario Scenarios\mom\scen0000
C:\Users\user\py310\Scripts\python.exe Scenarios\mom\tools\sim\balance_audit.py
```

Pass criteria:
- `test_mom_slic.py` exits `0` (`ALL PASS — 5 sphere element(s) verified`).
- `validate_scenario.py` exits `0` (`all scenario gates pass`).
- `balance_audit.py` shows balanced sphere unit counts/stats, expected `govern.txt` caps (`3 / 5 / 8 / 13`), and no stale `<= 5` player-bound caps in `mom_magic.slc`.

## Step 2: Live `Logging-SDL` Simulation

Run `run_sim.py` against both an early-game save (`AUTOSAVE-Willia`) and a mid-game save (`QUICKSAVE-Freya`):

```powershell
C:\Users\user\py310\Scripts\python.exe Scenarios\mom\tools\sim\run_sim.py AUTOSAVE-Willia 40 150
C:\Users\user\py310\Scripts\python.exe Scenarios\mom\tools\sim\run_sim.py QUICKSAVE-Freya 40 150
```

How `run_sim.py` drives turns reliably:
- Launches `ctp2-log.exe` via `uiwalk.Game` with `NO_HOOK=True`.
- Opens chat (`'`), runs `/reloadslic`, closes chatbox (`Enter`), runs a **magic SLIC smoke check** (`'j'` to open `MAGIC STATUS`, captures `.tmp\sim_<SAVE>_magic.png`, dismisses with `Esc`), then reopens chat for `/attach 1` and `/debugplayer 0`, closes chatbox, and pumps `End Turn` + `Enter` whenever `civ3log000.txt` pauses for `>= 2.0s` (note: `/rnd` inside an open chatbox stalls at `Director::AddBeginScheduler(2)`).
- Enforces a `35s` mtime staleness watchdog (`STALE_S = 35`) and `MAX_WAIT_S` bound (`<= 180s`).
- Captures `.tmp\sim_<SAVE>_magic.png` and `.tmp\sim_<SAVE>_end.png` — **always inspect both PNGs** alongside `civ3log000.txt`, never trust `rc=0` alone.
- Reports `MAGIC_SLIC_EVENTS` (magic/Abyss SLIC activity in `civ3log000.txt`) alongside `SLIC_ERRORS=0` and `PLAYER_CITIES_OBSERVED`.

## Step 3: Evaluate Log & Iterate

Check `run_sim.py` output + `ctp2_program\ctp\logs\civ3log000.txt`:
- **Zero SLIC errors:** `SLIC_ERRORS=0` (any `slic error`, `different types`, `Value out of bounds`, `not found in string` is a blocker to fix immediately).
- **No new/fatal Asserts:** Only known deferred vanilla CTP2 AI asserts (`HasFlankerUnitList`, `HasCargoData`, `cheapindex >= 0`) are tolerated; any new assert or `insert_ok` spike indicates a broken build list or unit/data defect.
- **Growth & pacing:** Verify AI players expand cities, build units/buildings, and Abyss Age 1→2→3 pacing behaves without Turn-1 Obelisk or instant empire wipes.

## Step 4: Package & Publish (When Converged)

```powershell
C:\Users\user\py310\Scripts\python.exe tools\build_mod_zip.py
gh release upload v7.1.0 Scenarios\mom\mom.zip -R thistleknot/ctp2-momjr --clobber
```
