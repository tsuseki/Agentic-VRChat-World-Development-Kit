# PillowRestCheck and PillowSnap (staged)

A measured check for pillows, cushions and bolsters that do not rest like real ones (balanced on a
corner, upright in the open, hovering, sunk), and a tool that seats one pillow on its sofa. Both
belong in `com.awdk.agenttools` and are kept here until they can be compiled: copying C# into the
package recompiles every open editor that uses it, which interrupts any bake, upload or long job
running there. Reference: `.omp/docs/unity-tools.md` "PillowRestCheck".

| File | Goes to |
|---|---|
| `Editor/PillowRestCheck.cs` | `.omp/unity-package/com.awdk.agenttools/Editor/` |
| `Editor/PillowSnap.cs` | `.omp/unity-package/com.awdk.agenttools/Editor/` |
| `Tests/Editor/PillowRestTests.cs` | `.omp/unity-package/com.awdk.agenttools/Tests/Editor/` |

Both use the package's internal `GateCheck`, `Gate`, `SurfaceIndex`, `GeoCache` and `JobRunner`, so
they compile only inside the package's `AWDK.AgentTools.Editor` assembly.

## Moving it in

Only when no editor that loads the package is baking, uploading or running a job.

1. Copy the three files to the folders above. Let Unity create their `.meta` files and commit those
   with them.
2. Register it in PropGate (`Editor/PropGate.cs`): add `new PillowRestWork(null, supportRoots, 60f,
   0.15f)` to the `checks` array in `Prepare`, and change "seven" and `CHECKS=7` in its comments to
   eight. In `Tests/Editor/GateTests.cs` `PropGate_RunsAllSevenAndWritesTheSummary`, expect
   `CHECKS=8` and 9 summary lines.
3. Bump `package.json` from 0.4.0 to 0.5.0 and add a `CHANGELOG.md` entry (new check, new tool,
   PropGate runs eight checks).
4. Refresh the editor and read the console: no `error CS`. Then run the EditMode tests
   `PillowRestTests` and `GateTests`; all pass.
5. In `.omp/docs/unity-tools.md`, drop "(staged, not in the package yet)", list PillowRestCheck with
   the PropGate checks, and point "Tests with planted defects" at `PillowRestTests.cs` as well. In
   `.omp/agents/dressing-reviewer.md` and `.omp/agents/world-builder.md`, drop the "while it is
   staged" hand measure and add a `PillowRestCheck` row to the PropGate tables. Then delete this
   folder.

## Calling it from the bridge (once moved in)

```
return AWDK.AgentTools.PillowRestCheck.Start("World/LivingRoom", "Temp/awdk");
return AWDK.AgentTools.PillowRestCheck.Status();   // until the last line ends with COMPLETE
return AWDK.AgentTools.PillowSnap.Seat("World/LivingRoom/Sofa/Pillow_L", "World/LivingRoom/Sofa", -1, 0);
```

`Start` is time-sliced like every PropGate check, and stops measuring after `budgetSeconds`; the
rows it skipped are `BUDGET` findings, so a cut-short run never reads clean. `PillowSnap.Seat`
handles one pillow in one short call.
