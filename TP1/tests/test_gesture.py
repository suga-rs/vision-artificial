import unittest

from gesture import (
    MUTE_TOGGLE,
    NEXT_TRACK,
    PLAY_PAUSE,
    PREVIOUS_TRACK,
    VOLUME_DOWN,
    VOLUME_UP,
    GestureSample,
    GestureTracker,
)
from media_control import SimulationController


def sample(category, timestamp, x=0.5, y=0.5, confidence=0.9):
    return GestureSample(category, confidence, x, y, timestamp)


class GestureTrackerTests(unittest.TestCase):
    def test_fist_and_palm_require_full_hold(self):
        fist = GestureTracker()
        self.assertIsNone(fist.update(sample("Closed_Fist", 0.0)))
        self.assertIsNone(fist.update(sample("Closed_Fist", 0.49)))
        self.assertEqual(fist.update(sample("Closed_Fist", 0.5)), PLAY_PAUSE)

        palm = GestureTracker()
        self.assertIsNone(palm.update(sample("Open_Palm", 0.0)))
        self.assertIsNone(palm.update(sample("Open_Palm", 0.79)))
        self.assertEqual(palm.update(sample("Open_Palm", 0.8)), MUTE_TOGGLE)

    def test_vertical_motion_rejects_small_and_diagonal_input(self):
        tracker = GestureTracker()
        tracker.update(sample("Victory", 0.0))
        tracker.update(sample("Victory", 0.31))
        self.assertIsNone(tracker.update(sample("Victory", 0.4, y=0.45)))
        self.assertEqual(tracker.update(sample("Victory", 0.5, y=0.15)), VOLUME_UP)

        diagonal = GestureTracker()
        diagonal.update(sample("Victory", 0.0))
        diagonal.update(sample("Victory", 0.31))
        self.assertIsNone(diagonal.update(sample("Victory", 0.5, x=0.2, y=0.2)))

    def test_horizontal_track_motion_is_optional(self):
        disabled = GestureTracker(enable_tracks=False)
        disabled.update(sample("Pointing_Up", 0.0))
        disabled.update(sample("Pointing_Up", 0.31))
        self.assertIsNone(disabled.update(sample("Pointing_Up", 0.5, x=0.8)))

        enabled = GestureTracker(enable_tracks=True)
        enabled.update(sample("Pointing_Up", 0.0))
        enabled.update(sample("Pointing_Up", 0.31))
        self.assertEqual(enabled.update(sample("Pointing_Up", 0.5, x=0.8)), NEXT_TRACK)

    def test_action_requires_rearming(self):
        tracker = GestureTracker()
        tracker.update(sample("Closed_Fist", 0.0))
        self.assertEqual(tracker.update(sample("Closed_Fist", 0.5)), PLAY_PAUSE)
        self.assertIsNone(tracker.update(sample("Closed_Fist", 1.2)))
        tracker.update(None)
        tracker.update(sample("Closed_Fist", 1.3))
        self.assertEqual(tracker.update(sample("Closed_Fist", 1.8)), PLAY_PAUSE)

        movement = GestureTracker()
        movement.update(sample("Victory", 0.0))
        movement.update(sample("Victory", 0.31))
        self.assertEqual(movement.update(sample("Victory", 0.5, y=0.15)), VOLUME_UP)
        self.assertIsNone(movement.update(sample("Victory", 1.0, y=0.75)))
        self.assertEqual(movement.update(sample("Victory", 1.31, y=0.75)), VOLUME_DOWN)
        self.assertIsNone(movement.update(sample("Victory", 1.4, y=0.15)))

    def test_low_confidence_and_outside_zone_are_ignored(self):
        tracker = GestureTracker()
        self.assertIsNone(tracker.update(sample("Closed_Fist", 0.0, confidence=0.2)))
        self.assertIsNone(tracker.update(sample("Open_Palm", 1.0, x=0.05)))


class SimulationControllerTests(unittest.TestCase):
    def test_all_actions_update_only_local_state(self):
        controller = SimulationController(volume=50)
        self.assertEqual(controller.apply(PLAY_PAUSE).state.playback, "Playing")
        self.assertTrue(controller.apply(MUTE_TOGGLE).state.muted)
        self.assertEqual(controller.apply(VOLUME_UP).state.volume, 55)
        self.assertEqual(controller.apply(VOLUME_DOWN).state.volume, 50)
        self.assertIn("Next track", controller.apply(NEXT_TRACK).message)
        self.assertIn("Previous track", controller.apply(PREVIOUS_TRACK).message)


if __name__ == "__main__":
    unittest.main()
