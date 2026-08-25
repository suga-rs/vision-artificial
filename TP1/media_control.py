"""Simulation and Windows implementations of the five media actions."""

from dataclasses import dataclass
import ctypes
import os

from gesture import (
    MUTE_TOGGLE,
    NEXT_TRACK,
    PLAY_PAUSE,
    PREVIOUS_TRACK,
    VOLUME_DOWN,
    VOLUME_UP,
)


@dataclass
class MediaState:
    volume: int
    muted: bool
    playback: str


@dataclass
class ActionResult:
    message: str
    state: MediaState


class SimulationController:
    def __init__(self, volume: int = 50) -> None:
        self.state = MediaState(volume=max(0, min(100, volume)), muted=False, playback="Paused")

    def apply(self, action: str) -> ActionResult:
        if action == PLAY_PAUSE:
            self.state.playback = "Paused" if self.state.playback == "Playing" else "Playing"
            message = f"Simulated: {self.state.playback}"
        elif action == MUTE_TOGGLE:
            self.state.muted = not self.state.muted
            message = "Simulated: Muted" if self.state.muted else "Simulated: Sound on"
        elif action in (VOLUME_UP, VOLUME_DOWN):
            step = 5 if action == VOLUME_UP else -5
            self.state.volume = max(0, min(100, self.state.volume + step))
            message = f"Simulated: Volume {self.state.volume}%"
        elif action == NEXT_TRACK:
            message = "Simulated: Next track"
        elif action == PREVIOUS_TRACK:
            message = "Simulated: Previous track"
        else:
            raise ValueError(f"Unknown action: {action}")
        return ActionResult(message, self.state)


class WindowsController:
    VK_MEDIA_NEXT_TRACK = 0xB0
    VK_MEDIA_PREV_TRACK = 0xB1
    VK_MEDIA_PLAY_PAUSE = 0xB3
    KEYEVENTF_KEYUP = 0x0002

    def __init__(self) -> None:
        if os.name != "nt":
            raise RuntimeError("Windows media control is only available on Windows")
        try:
            from pycaw.pycaw import AudioUtilities

            self._speakers = AudioUtilities.GetSpeakers()
            self._endpoint = self._speakers.EndpointVolume
            volume = int(round(self._endpoint.GetMasterVolumeLevelScalar() * 100))
            muted = bool(self._endpoint.GetMute())
        except Exception as exc:
            raise RuntimeError(f"Windows audio control is unavailable: {exc}") from exc
        self.state = MediaState(volume, muted, "Unknown")

    def apply(self, action: str) -> ActionResult:
        if action == PLAY_PAUSE:
            self._press_media_key(self.VK_MEDIA_PLAY_PAUSE)
            self.state.playback = "Paused" if self.state.playback == "Playing" else "Playing"
            message = f"Playback requested: {self.state.playback}"
        elif action == MUTE_TOGGLE:
            muted = not bool(self._endpoint.GetMute())
            self._endpoint.SetMute(int(muted), None)
            self.state.muted = muted
            message = "Muted" if muted else "Sound on"
        elif action in (VOLUME_UP, VOLUME_DOWN):
            current = int(round(self._endpoint.GetMasterVolumeLevelScalar() * 100))
            step = 5 if action == VOLUME_UP else -5
            target = max(0, min(100, current + step))
            self._endpoint.SetMasterVolumeLevelScalar(target / 100.0, None)
            self.state.volume = target
            message = f"Volume {target}%"
        elif action == NEXT_TRACK:
            self._press_media_key(self.VK_MEDIA_NEXT_TRACK)
            message = "Next track requested"
        elif action == PREVIOUS_TRACK:
            self._press_media_key(self.VK_MEDIA_PREV_TRACK)
            message = "Previous track requested"
        else:
            raise ValueError(f"Unknown action: {action}")
        return ActionResult(message, self.state)

    @staticmethod
    def _press_media_key(key_code: int) -> None:
        user32 = ctypes.windll.user32
        user32.keybd_event(key_code, 0, 0, 0)
        user32.keybd_event(key_code, 0, WindowsController.KEYEVENTF_KEYUP, 0)
