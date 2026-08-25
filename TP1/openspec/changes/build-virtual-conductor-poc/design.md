## Context

The repository currently contains planning material but no application structure. The proof of concept runs locally on Windows 10/11 with Python 3.10 or 3.11, a webcam, and an official MediaPipe gesture model. See `proposal.md` for motivation and `specs/virtual-conductor-control/spec.md` for observable behavior.

The design must stay easy to read in a classroom setting. It should expose gesture thresholds as named configuration values, avoid frameworks and persistence, and isolate Windows side effects so recognition can run in simulation mode.

## Goals / Non-Goals

**Goals:**

- Keep the complete flow understandable from a small entry point.
- Separate deterministic gesture state from camera/model and Windows side effects.
- Make recognition thresholds easy to tune during manual trials.
- Recover resources cleanly and give short, useful startup errors.

**Non-Goals:**

- A reusable gesture framework, plugin system, GUI toolkit, installer, or package publication.
- Automated camera, MediaPipe model, or Windows multimedia integration testing.
- Custom model training, multi-hand interaction, recorded video, telemetry, or cross-platform control.

## Decisions

### Use a flat, three-module application

Use `main.py` for startup, the camera loop, MediaPipe callback/result handoff, and OpenCV drawing; `gesture.py` for smoothing, stability, motion classification, cooldown, and re-arming; and `media_control.py` for real and simulated media actions. Add only `requirements.txt`, a short `README.md`, the downloaded model asset, and one focused gesture test file.

This layout keeps responsibilities visible without introducing packages, interfaces, dependency injection, or many one-class files. A single script was considered, but it would mix timing state and operating-system effects, making the most important logic harder to explain and safely test.

### Use MediaPipe Gesture Recognizer in live-stream mode

The application submits timestamped mirrored RGB frames to one MediaPipe `GestureRecognizer` configured for up to two hands and `LIVE_STREAM`. Its callback stores only the latest completed result for the display loop to consume. Input is actionable only when exactly one hand is returned; a second hand suppresses actions. The official categories identify the four required hand poses, while normalized landmarks provide a representative hand position and drawing data.

Live-stream mode matches webcam use and may drop frames to preserve responsiveness. Synchronous image processing was considered because it is simpler, but it can unnecessarily block capture and conflicts with the plan's low-latency live-stream approach.

### Keep gesture recognition as one small state machine

`gesture.py` receives timestamped samples containing category, confidence, and representative position. It applies exponential smoothing, verifies the active zone and pose stability, compares displacement against vertical/horizontal thresholds, and emits at most one semantic action. Named constants hold confidence, duration, distance, dominance, cooldown, and active-zone values.

Hold gestures use elapsed time rather than frame counts. Movement gestures measure displacement from the first stable point and require one axis to dominate. Any invalid sample clears or safely re-arms the relevant state. This direct state machine is easier to explain than a generic event pipeline or classifier abstraction.

### Isolate Windows commands behind two concrete controllers

`media_control.py` exposes the few operations the entry point needs: play/pause, mute toggle, volume step, and optional track navigation. A Windows controller uses pycaw/comtypes for master volume and mute, and `ctypes` media commands for playback/navigation. A simulation controller updates local state and returns action descriptions without operating-system changes.

The controller returns the state it can verify for the overlay. Playback state may be represented as the last requested state because generic media-key APIs do not guarantee query access to every active player. Adding a broad cross-platform abstraction was rejected because Windows is the explicit target.

### Prefer manual acceptance trials plus narrow unit tests

One small test module feeds synthetic timestamped samples to the gesture state machine. It covers the primary gestures, rejection of short/diagonal movement, and single-action cooldown behavior. The gesture success-rate and latency criteria are checked through a short manual checklist in the README using the real camera and Windows controls.

Mock-heavy tests of OpenCV, MediaPipe, COM, or `ctypes` would add more code than confidence for this proof of concept and are intentionally excluded.

## Risks / Trade-offs

- [Gesture categories or handedness vary with camera conditions] → Mirror consistently, use confidence/stability thresholds, and expose a few tuning constants.
- [The asynchronous recognizer drops frames] → Base holds and cooldowns on monotonic timestamps rather than frame counts, and always render the latest available result.
- [Media key support differs between player applications] → State the dependency on the active Windows player and show the last requested playback action.
- [PyCAW or the camera fails at startup] → Catch initialization errors, name the unavailable component, and always run cleanup in `finally`.
- [Thresholds tuned for one environment may feel strict elsewhere] → Keep them together as documented constants and validate with both hands under a few normal lighting conditions.
- [Optional track controls expand the demonstration] → Implement them only after play/pause, mute, and volume meet the acceptance trials.

## Migration Plan

No migration is required because this is a new local proof of concept. Implementation can be removed by deleting its added source, model, dependency, README, and test files; it does not alter persisted user data or system configuration.
