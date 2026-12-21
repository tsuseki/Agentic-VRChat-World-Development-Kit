---
title: AVPro video speakers ignore AudioSource.mute and 3D distance in the client: disable the AudioSource to silence them
topic: audio-video-ui
tags: [avpro, vizvid, video-player, audio, mute, spatial, clientsim, isolation]
summary: In the real VRChat client, AVPro audio reaches a VRCAVProVideoSpeaker's AudioSource through its filter chain, so mute and 3D falloff do not silence it; set AudioSource.enabled = false. ClientSim does not show this.
sources: in-house
---
**Symptom:** a world with several video players (one house player plus per-room players on teleport islands 250–300 m away, each room speaker 3D with a 12–20 m reach, muted by a zone script when the local player is elsewhere) plays every player everywhere in Build & Test, including the house player inside the rooms. In ClientSim every check passes: the speakers report muted, 3D, far away.

**Cause:** AVPro feeds the speaker's AudioSource from its native plugin through the source's audio filter chain, not as a clip. Logged in the client: the speakers read `isPlaying=False`, `mute=True` and `spatialBlend=1` at 270–300 m while they were plainly audible. Neither the mute flag nor the 3D distance attenuation acts on that injected audio. ClientSim plays URLs through Unity's video player into a normal voice, so it can't show this.

**Fix:** to silence a speaker for the local player, set `AudioSource.enabled = false` as well as `mute = true`; to bring it back, `enabled = true`. Write both every check, only when they differ. Keep the player itself playing, so un-silencing is instant and in sync. Verified in the client: house only the house player; inside a room only that room's player.

**Recurrence:** the fix was made in one world and written only as this note, while the always-loaded rule kept prescribing "falloff ends at the area's edge, or muted". The next world followed the rule, passed ClientSim and shipped the same bug. A lesson that contradicts a rule must change the rule. Now: hard rule 16, template `VideoAudioZones`, build blocker `VideoAudioGate`.

**Verify:** a temporary `Debug.Log` every 10 s of each speaker's `enabled/mute/volume/spatialBlend/distance` read from `output_log_*.txt`, plus listening in Build & Test in the house and in each room. Never trust ClientSim for video audio isolation.
