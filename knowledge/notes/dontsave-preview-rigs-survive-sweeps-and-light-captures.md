---
title: DontSave preview rigs are invisible to FindObjectsOfType and light every edit-mode capture
topic: agent-workflow-verification
tags: [HideFlags.DontSave, preview rig, realtime light, FindObjectsOfType, FindObjectsOfTypeAll, capture, sweep, audit]
summary: Helper objects created with HideFlags.DontSave are skipped by FindObjectsOfType, so name sweeps and "0 realtime lights" audits pass while a leaked preview light rig keeps lighting every editor capture; sweep and count with Resources.FindObjectsOfTypeAll.
---
**Symptom:** Edit-mode review captures of a baked dusk world showed saturated orange tree crowns, a washed-out lamp-lit terrace with no contact shadows and oversized lamp pools. Several fix rounds and re-bakes did not cure it, while every audit reported 0 realtime lights and 0 temporary objects. The saved scene and builds were fine.

**Cause:** An unbaked-lighting preview tool had created stand-in realtime lights (a sun plus one point light per baked light, 97 objects) with `HideFlags.DontSave`. Its own cleanup, the temp-object name sweep and the realtime-light count all used `Object.FindObjectsOfType`, which does not return `DontSave` / `HideAndDontSave` objects, so the rig was never destroyed and never counted. Not being part of the scene, it survived saves and stayed alive for the whole editor session, adding realtime light on top of the lightmaps in every Scene view and every capture.

**Fix / rule:**
- Sweep and count hidden objects with `Resources.FindObjectsOfTypeAll<T>()`, filtering out assets and prefabs (`!EditorUtility.IsPersistent(o)`) and keeping objects whose `hideFlags` include `DontSave` or whose scene is not valid:
```csharp
foreach (var l in Resources.FindObjectsOfTypeAll<Light>())
    if (!EditorUtility.IsPersistent(l) && l.enabled && l.gameObject.activeInHierarchy
        && l.lightmapBakeType != LightmapBakeType.Baked) hiddenOrSceneRealtime++;   // must be 0 before judging a bake
```
- A tool that creates `DontSave` helpers must find them the same way when it cleans up (or keep static references and destroy those), never with `FindObjectsOfType`.
- Before the first capture of a review or fix round, run the hidden-light count. A non-zero result invalidates every capture taken in that editor session since the rig appeared.

**Verify:** Same-pose A/B with and without the rig: 54 % of pixels changed by more than 2 % on an aerial view; lamp-lit terrace views changed on 58-77 % of pixels with mean luminance dropping 84 -> 58 once the rig was gone. After the fix the check reports hidden lights separately and returned 0.

**Pitfalls:** A scan that filters on `gameObject.scene.IsValid()` also misses these objects. Earlier verdicts ("palms too orange", "platform washed out") made from affected captures must be re-judged from clean re-shoots, not carried forward.

Related: [sweep-leftover-capture-rigs-before-commit-or-bake](sweep-leftover-capture-rigs-before-commit-or-bake.md), [realtime-preview-lights-wash-out-baked-scenes](realtime-preview-lights-wash-out-baked-scenes.md)
