"""Record the sound ONE process (and its children) sends to Windows, whatever else is playing.

WASAPI process loopback (Windows 10 2004+). It only listens to the audio engine's output, like OBS'
"application audio capture"; it doesn't touch the process. Used to prove in a real test client which
video players are heard and how loud, which component states and ClientSim do not show reliably.

  python proc_audio.py <pid> <seconds> out.wav      -> writes the wav, prints RMS / peak in dBFS
  from proc_audio import record, rms_db             -> float32 array [frames, 2] at 48 kHz
"""
from __future__ import annotations

import ctypes
import sys
import threading
import time
import wave
from ctypes import POINTER, Structure, Union, byref, c_byte, c_uint32, c_uint64, c_void_p, c_wchar_p, cast, sizeof, wintypes

import comtypes
import numpy as np
from comtypes import COMMETHOD, GUID, HRESULT, COMObject, IUnknown

RATE = 48000
HOP_S = 0.02


class WAVEFORMATEX(Structure):
    _pack_ = 1
    _fields_ = [("wFormatTag", ctypes.c_uint16), ("nChannels", ctypes.c_uint16), ("nSamplesPerSec", c_uint32),
                ("nAvgBytesPerSec", c_uint32), ("nBlockAlign", ctypes.c_uint16), ("wBitsPerSample", ctypes.c_uint16),
                ("cbSize", ctypes.c_uint16)]


class ACTIVATION_PARAMS(Structure):
    _fields_ = [("ActivationType", c_uint32), ("TargetProcessId", c_uint32), ("ProcessLoopbackMode", c_uint32)]


class BLOB(Structure):
    _fields_ = [("cbSize", c_uint32), ("pBlobData", c_void_p)]


class PROPVARIANT(Structure):
    class _U(Union):
        _fields_ = [("blob", BLOB), ("pad", c_byte * 16)]
    _fields_ = [("vt", ctypes.c_uint16), ("r1", ctypes.c_uint16), ("r2", ctypes.c_uint16), ("r3", ctypes.c_uint16), ("u", _U)]


class IAgileObject(IUnknown):
    _iid_ = GUID("{94EA2B94-E9CC-49E0-C0FF-EE64CA8F5B90}")
    _methods_ = []


class IAudioClient(IUnknown):
    _iid_ = GUID("{1CB9AD4C-DBFA-4C32-B178-C2F568A703B2}")
    _methods_ = [
        COMMETHOD([], HRESULT, "Initialize", (["in"], c_uint32), (["in"], c_uint32), (["in"], ctypes.c_int64),
                  (["in"], ctypes.c_int64), (["in"], POINTER(WAVEFORMATEX)), (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "GetBufferSize", (["out"], POINTER(c_uint32))),
        COMMETHOD([], HRESULT, "GetStreamLatency", (["out"], POINTER(ctypes.c_int64))),
        COMMETHOD([], HRESULT, "GetCurrentPadding", (["out"], POINTER(c_uint32))),
        COMMETHOD([], HRESULT, "IsFormatSupported", (["in"], c_uint32), (["in"], c_void_p), (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "GetMixFormat", (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "GetDevicePeriod", (["in"], c_void_p), (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "Start"),
        COMMETHOD([], HRESULT, "Stop"),
        COMMETHOD([], HRESULT, "Reset"),
        COMMETHOD([], HRESULT, "SetEventHandle", (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "GetService", (["in"], POINTER(GUID)), (["out"], POINTER(POINTER(IUnknown)))),
    ]


class IAudioCaptureClient(IUnknown):
    _iid_ = GUID("{C8ADBD64-E71E-48A0-A4DE-185C395CD317}")
    _methods_ = [
        COMMETHOD([], HRESULT, "GetBuffer", (["in"], POINTER(c_void_p)), (["in"], POINTER(c_uint32)),
                  (["in"], POINTER(c_uint32)), (["in"], c_void_p), (["in"], c_void_p)),
        COMMETHOD([], HRESULT, "ReleaseBuffer", (["in"], c_uint32)),
        COMMETHOD([], HRESULT, "GetNextPacketSize", (["out"], POINTER(c_uint32))),
    ]


class IActivateOperation(IUnknown):
    _iid_ = GUID("{72A22D78-CDE4-431D-B8CC-843A71199B6D}")
    _methods_ = [COMMETHOD([], HRESULT, "GetActivateResult", (["in"], POINTER(ctypes.c_long)),
                           (["in"], POINTER(POINTER(IUnknown))))]


class ICompletionHandler(IUnknown):
    _iid_ = GUID("{41D949AB-9862-444A-80F6-C261334DA5EB}")
    _methods_ = [COMMETHOD([], HRESULT, "ActivateCompleted", (["in"], POINTER(IActivateOperation)))]


class _Handler(COMObject):
    _com_interfaces_ = [ICompletionHandler, IAgileObject]

    def __init__(self):
        super().__init__()
        self.done = threading.Event()

    def ActivateCompleted(self, this, op=None):
        self.done.set()
        return 0


def _activate(pid: int):
    params = ACTIVATION_PARAMS(1, pid, 0)  # PROCESS_LOOPBACK, include the target's process tree
    pv = PROPVARIANT()
    pv.vt = 65  # VT_BLOB
    pv.u.blob = BLOB(sizeof(params), cast(byref(params), c_void_p))
    handler = _Handler()
    op = POINTER(IActivateOperation)()
    fn = ctypes.WinDLL("Mmdevapi").ActivateAudioInterfaceAsync
    fn.argtypes = [c_wchar_p, POINTER(GUID), c_void_p, POINTER(ICompletionHandler), POINTER(POINTER(IActivateOperation))]
    fn.restype = ctypes.HRESULT
    fn("VAD\\Process_Loopback", byref(IAudioClient._iid_), byref(pv), handler.QueryInterface(ICompletionHandler), byref(op))
    if not handler.done.wait(10):
        raise TimeoutError("audio activation did not complete")
    hr = ctypes.c_long()
    unk = POINTER(IUnknown)()
    op.GetActivateResult(byref(hr), byref(unk))
    if hr.value:
        raise OSError(f"process loopback activation failed: 0x{hr.value & 0xFFFFFFFF:08X}")
    return unk.QueryInterface(IAudioClient)


def record(pid: int, seconds: float) -> np.ndarray:
    try:
        comtypes.CoInitializeEx(comtypes.COINIT_MULTITHREADED)
    except OSError:
        pass  # this thread is already initialised
    client = _activate(pid)
    fmt = WAVEFORMATEX(3, 2, RATE, RATE * 8, 8, 32, 0)  # float32 stereo
    client.Initialize(0, 0x00020000 | 0x80000000 | 0x08000000, 2_000_000, 0, byref(fmt), None)  # LOOPBACK | AUTOCONVERTPCM | SRC_DEFAULT_QUALITY
    cap = client.GetService(byref(IAudioCaptureClient._iid_)).QueryInterface(IAudioCaptureClient)
    want = int(seconds * RATE)
    out, got = [], 0
    client.Start()
    end = time.time() + seconds + 1.0
    try:
        while got < want and time.time() < end:
            n = cap.GetNextPacketSize()
            if not n:
                time.sleep(0.005)
                continue
            data, frames, flags = c_void_p(), c_uint32(), c_uint32()
            cap.GetBuffer(byref(data), byref(frames), byref(flags), None, None)
            if flags.value & 2 or not data.value:
                buf = np.zeros((frames.value, 2), np.float32)
            else:
                buf = np.ctypeslib.as_array(cast(data, POINTER(ctypes.c_float)), (frames.value * 2,)).reshape(-1, 2).copy()
            cap.ReleaseBuffer(frames.value)
            out.append(buf)
            got += frames.value
    finally:
        client.Stop()
    # No packets at all = the process sent nothing to the audio engine: real silence, but callers need a control that is not silent.
    pcm = np.concatenate(out) if out else np.zeros((0, 2), np.float32)
    return pcm[:want] if len(pcm) >= want else np.vstack([pcm, np.zeros((want - len(pcm), 2), np.float32)])


def rms_db(pcm: np.ndarray) -> float:
    r = float(np.sqrt(np.mean(np.square(pcm, dtype=np.float64)))) if len(pcm) else 0.0
    return 20 * np.log10(max(r, 1e-7))


def save_wav(pcm: np.ndarray, path: str) -> None:
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(pcm, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    pcm = record(int(sys.argv[1]), float(sys.argv[2]))
    if len(sys.argv) > 3:
        save_wav(pcm, sys.argv[3])
    print(f"{len(pcm) / RATE:.2f} s  rms {rms_db(pcm):.1f} dBFS  peak {20 * np.log10(max(float(np.abs(pcm).max()), 1e-7)):.1f} dBFS")
