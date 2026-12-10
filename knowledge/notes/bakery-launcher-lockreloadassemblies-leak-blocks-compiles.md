---
title: Bake launchers that call LockReloadAssemblies and never unlock stop Unity from compiling
topic: bakery-scripted-bakes
tags: [bakery, editor bridge, LockReloadAssemblies, DisallowAutoRefresh, compile, isCompiling, scripted bake]
summary: A scripted Bakery launcher that locks assembly reload and auto-refresh once per bake and never releases them piles up locks; after a few bakes Unity stops recompiling (isCompiling stays true, Refresh and RequestScriptCompilation do nothing). Unlock once per lock.
sources: [Tropical final bake 2026-12-10, BoothAssets/Tools/world/tropical_main_bake.py]
---
**When:** a scripted bake session (many launches from `eval`) where a new or edited editor script never compiles, `isCompiling` stays true, `AssetDatabase.Refresh()` and `CompilationPipeline.RequestScriptCompilation()` return but nothing happens.

**Cause:** the session launchers (`L8` / `LAUNCH` style: `LockReloadAssemblies()` + `AssetDatabase.DisallowAutoRefresh()` so the domain does not reload mid-bake) take the lock once per bake. The lock is counted, not boolean. Nothing released it, so after N bakes N locks were held and no reload or compile could ever run.

**Rules:**
- Pair every `EditorApplication.LockReloadAssemblies()` with `EditorApplication.UnlockReloadAssemblies()` and every `AssetDatabase.DisallowAutoRefresh()` with `AssetDatabase.AllowAutoRefresh()`, once per bake, after the bake and post-bake chain finish (`release_editor_locks` in `Tools/world/tropical_main_bake.py` does it).
- Locks are counters: if compiles stall, call both Unlock/Allow in a loop (about 40 calls drained the backlog here), then `Refresh`; check `EditorApplication.isCompiling` falls to false.
- Wrap the bake in try/finally so a failed or cancelled bake still unlocks.
