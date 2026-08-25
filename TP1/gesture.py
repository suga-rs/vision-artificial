"""Small state machine that turns MediaPipe samples into media actions."""

from dataclasses import dataclass


MIN_CONFIDENCE = 0.65
FIST_HOLD_SECONDS = 0.5
PALM_HOLD_SECONDS = 0.8
MOVEMENT_STABLE_SECONDS = 0.3
MOVEMENT_DISTANCE = 0.10
AXIS_DOMINANCE = 1.5
COOLDOWN_SECONDS = 0.45
SMOOTHING_ALPHA = 0.45
ACTIVE_ZONE = (0.15, 0.15, 0.85, 0.85)  # left, top, right, bottom

PLAY_PAUSE = "play_pause"
MUTE_TOGGLE = "mute_toggle"
VOLUME_UP = "volume_up"
VOLUME_DOWN = "volume_down"
NEXT_TRACK = "next_track"
PREVIOUS_TRACK = "previous_track"

KNOWN_GESTURES = {"Closed_Fist", "Open_Palm", "Victory", "Pointing_Up"}


@dataclass(frozen=True)
class GestureSample:
    category: str
    confidence: float
    x: float
    y: float
    timestamp: float


class GestureTracker:
    """Keep just enough history to reject tremors and repeated actions."""

    def __init__(self, enable_tracks: bool = False) -> None:
        self.enable_tracks = enable_tracks
        self.gesture = "None"
        self.direction = "-"
        self._pose = ""
        self._pose_since = 0.0
        self._start = (0.0, 0.0)
        self._smooth = (0.0, 0.0)
        self._armed = True
        self._last_action_at = float("-inf")
        self._rearm_anchor = (0.0, 0.0)
        self._rearm_axis = ""
        self._rearm_sign = 0

    def update(self, sample: GestureSample | None) -> str | None:
        if sample is None:
            self.gesture = "None"
            self.direction = "-"
            self._reset_pose()
            return None

        if not self._is_qualified(sample):
            self.gesture = "Uncertain"
            self.direction = "-"
            self._reset_pose()
            return None

        self.gesture = sample.category
        if sample.category != self._pose:
            self._pose = sample.category
            self._pose_since = sample.timestamp
            self._start = (sample.x, sample.y)
            self._smooth = (sample.x, sample.y)
            self._armed = True
            self._rearm_axis = ""
            self.direction = "-"
        else:
            old_x, old_y = self._smooth
            a = SMOOTHING_ALPHA
            self._smooth = (
                a * sample.x + (1.0 - a) * old_x,
                a * sample.y + (1.0 - a) * old_y,
            )

        if not self._armed:
            self._try_rearm_movement(sample.timestamp)
            return None
        if sample.timestamp - self._last_action_at < COOLDOWN_SECONDS:
            return None

        elapsed = sample.timestamp - self._pose_since
        if sample.category == "Closed_Fist" and elapsed >= FIST_HOLD_SECONDS:
            return self._emit(PLAY_PAUSE, sample.timestamp)
        if sample.category == "Open_Palm" and elapsed >= PALM_HOLD_SECONDS:
            return self._emit(MUTE_TOGGLE, sample.timestamp)
        if elapsed < MOVEMENT_STABLE_SECONDS:
            return None

        if sample.category == "Victory":
            return self._vertical_action(sample.timestamp)
        if sample.category == "Pointing_Up" and self.enable_tracks:
            return self._horizontal_action(sample.timestamp)
        return None

    def _is_qualified(self, sample: GestureSample) -> bool:
        left, top, right, bottom = ACTIVE_ZONE
        return (
            sample.category in KNOWN_GESTURES
            and sample.confidence >= MIN_CONFIDENCE
            and left <= sample.x <= right
            and top <= sample.y <= bottom
        )

    def _vertical_action(self, timestamp: float) -> str | None:
        dx = self._smooth[0] - self._start[0]
        dy = self._smooth[1] - self._start[1]
        if abs(dy) < MOVEMENT_DISTANCE or abs(dy) < AXIS_DOMINANCE * abs(dx):
            return None
        self.direction = "Up" if dy < 0 else "Down"
        return self._emit(VOLUME_UP if dy < 0 else VOLUME_DOWN, timestamp, "y", -1 if dy < 0 else 1)

    def _horizontal_action(self, timestamp: float) -> str | None:
        dx = self._smooth[0] - self._start[0]
        dy = self._smooth[1] - self._start[1]
        if abs(dx) < MOVEMENT_DISTANCE or abs(dx) < AXIS_DOMINANCE * abs(dy):
            return None
        self.direction = "Right" if dx > 0 else "Left"
        return self._emit(NEXT_TRACK if dx > 0 else PREVIOUS_TRACK, timestamp, "x", 1 if dx > 0 else -1)

    def _emit(self, action: str, timestamp: float, axis: str = "", sign: int = 0) -> str:
        self._armed = False
        self._last_action_at = timestamp
        self._rearm_anchor = self._smooth
        self._rearm_axis = axis
        self._rearm_sign = sign
        return action

    def _try_rearm_movement(self, timestamp: float) -> None:
        if not self._rearm_axis or timestamp - self._last_action_at < COOLDOWN_SECONDS:
            return
        axis_index = 0 if self._rearm_axis == "x" else 1
        return_distance = self._smooth[axis_index] - self._rearm_anchor[axis_index]
        if abs(return_distance) >= MOVEMENT_DISTANCE / 2 and return_distance * self._rearm_sign < 0:
            self._armed = True
            self._pose_since = timestamp
            self._start = self._smooth
            self._rearm_axis = ""
            self.direction = "-"

    def _reset_pose(self) -> None:
        self._pose = ""
        self._armed = True
        self._rearm_axis = ""
