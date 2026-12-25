"""Loaded by `tool.py blender` before the task script: Cycles renders and denoises on the graphics card.

Denoising is the part that matters: on a busy CPU it took 14 of 15 s per preview picture, on the card < 1 s.

`--factory-startup` leaves Cycles on the CPU, and most scripts also reset the file, so the choice is
re-applied at every render start. Falls back to the CPU when no device is found."""
import bpy
from bpy.app.handlers import persistent


@persistent
def _use_gpu(scene, *_):
    if scene.render.engine != "CYCLES":
        return
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue  # not offered on this platform
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            scene.cycles.denoising_use_gpu = True
            return
    prefs.compute_device_type = "NONE"


bpy.app.handlers.render_init.append(_use_gpu)
