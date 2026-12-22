---
title: An audio filter component on an AVPro speaker, even a disabled one, kills its distance falloff and mute in the client
topic: audio-video-ui
tags: [avpro, vizvid, video-player, audio, mute, falloff, low-pass, underwater, clientsim, isolation]
summary: With an AudioLowPassFilter on a VRCAVProVideoSpeaker's GameObject, enabled or not, the real VRChat client plays the speaker at full volume at every distance and ignores mute. Without it both work. ClientSim does not show this.
sources: in-house
---
**Symptom:** a world with several video players (one main player plus per-room players on teleport islands 250–300 m away) plays every player everywhere in Build & Test, at full volume at any distance. In ClientSim every check passes: the speakers report muted, 3D, far away.

**Cause:** an audio filter component on the speaker's GameObject. The kit's underwater installer gave every scene AudioSource a disabled `AudioLowPassFilter` for the underwater muffle, video speakers included. Lab world, one AVPro player, pink noise, the client's own output recorded:

| Speaker | 5 m | 60 m | 85 m | 110 m | muted | `isPlaying` |
|---|---|---|---|---|---|---|
| no filter | -81 dB | -81 | -88 | silent | silent | True |
| filter component, disabled | -60 | -60 | -60 | -60 | -60 | False |
| filter component, enabled | -60 | -60 | -60 | -60 | -60 | False |

The spatializer setting makes no difference to this. `isPlaying=False` on an audible speaker is the tell-tale. Only the low-pass filter was measured; the other built-in filters are assumed to do the same.

**Fix:** remove the filter component (disabling it is not enough). The kit's underwater effect no longer touches sound at all. After the removal, in the real world: level follows the custom rolloff within 3 dB from 60 to 110 m, silence past the end.

**Still use `AudioSource.enabled = false` for isolation** (hard rule 16): it held even with the filter present, while mute and falloff fail silently as soon as any tool adds a filter.

**Not proven:** the same world also had TVs that stayed silent after being switched off and on (8 of 18 tries). After the filter was removed: 0 of 54. The lab did not reproduce that fault on its own.

**Recurrence:** this was first written down as "AVPro ignores mute and distance in the client", a symptom taken for a law of the platform. It hid our own defect for two weeks. Before blaming the platform, compare against a bare object without our components.

**Verify:** `VideoAudioGate.Check()` (fails on a filter, blocks the SDK build), then `.omp/scripts/e2e/scenarios/video_falloff.py` and `video_isolation.py`, which record a real test client. Never trust ClientSim for video audio.
