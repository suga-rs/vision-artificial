## Purpose

Provide a clear, local proof of concept for controlling common Windows media functions through deliberate single-hand gestures observed by a webcam.

## ADDED Requirements

### Requirement: Live hand visualization
The system SHALL show mirrored webcam video, a visible active zone, and the 21 landmarks and connections of at most one detected hand in real time.

#### Scenario: Hand is visible in the active zone
- **WHEN** the camera provides a frame and one hand is detected inside the active zone
- **THEN** the system displays the frame with that hand's landmarks and connections

#### Scenario: No usable hand is detected
- **WHEN** no hand is detected, more than one hand is present, or the selected hand is outside the active zone
- **THEN** the system displays the video without executing a media action

### Requirement: Input qualification
The system SHALL only confirm gestures whose confidence meets the configured threshold and whose finger configuration remains stable for the configured duration. It MUST ignore ambiguous, low-confidence, too-small, or predominantly diagonal movements.

#### Scenario: Stable confident input
- **WHEN** a recognized finger configuration remains above the confidence threshold for its required duration
- **THEN** the system makes that configuration eligible for its associated hold or movement action

#### Scenario: Unreliable input
- **WHEN** confidence is insufficient, the configuration changes too soon, or motion does not meet the configured distance and direction thresholds
- **THEN** the system executes no action and reports no confirmed gesture

### Requirement: Play and pause gesture
The system SHALL toggle the active Windows media session between play and pause after a closed fist is held for at least 0.5 seconds.

#### Scenario: Fist hold is completed
- **WHEN** a qualified closed fist remains stable in the active zone for at least 0.5 seconds
- **THEN** the system sends exactly one play/pause command and updates the displayed playback state

### Requirement: Mute gesture
The system SHALL toggle Windows audio mute after an open palm is held for at least 0.8 seconds.

#### Scenario: Open-palm hold is completed
- **WHEN** a qualified open palm remains stable in the active zone for at least 0.8 seconds
- **THEN** the system changes mute state exactly once and displays the resulting state

### Requirement: Stepped volume gesture
The system SHALL change Windows master volume by one 5 percentage-point step when a qualified two-finger gesture completes a clear vertical movement.

#### Scenario: Upward movement
- **WHEN** a stable index-and-middle-finger gesture moves upward beyond the vertical threshold without excessive horizontal displacement
- **THEN** the system raises volume by 5 percentage points, capped at 100%, and displays the resulting percentage

#### Scenario: Downward movement
- **WHEN** a stable index-and-middle-finger gesture moves downward beyond the vertical threshold without excessive horizontal displacement
- **THEN** the system lowers volume by 5 percentage points, floored at 0%, and displays the resulting percentage

### Requirement: One action per deliberate gesture
The system SHALL apply a short cooldown after an action and SHALL require a neutral state or a new qualified movement before the same gesture can act again.

#### Scenario: Gesture remains held after acting
- **WHEN** an action has executed and the triggering hand pose remains unchanged
- **THEN** the system executes no additional action until the configured re-arm condition is met

#### Scenario: User performs a new gesture
- **WHEN** the hand returns to neutral and then completes another qualified gesture after cooldown
- **THEN** the system permits one new associated action

### Requirement: Visual status feedback
The system SHALL overlay the current recognized gesture, movement direction, last action, master volume percentage, mute state, and playback state. Confirmed input SHALL produce visible feedback within approximately 500 milliseconds under normal operating conditions.

#### Scenario: Action is executed
- **WHEN** a qualified gesture causes a media action
- **THEN** the overlay reflects the gesture, action, and resulting known state without waiting for another gesture

### Requirement: Safe simulation mode
The system SHALL offer a simulation mode that processes gestures and displays intended actions without sending commands to Windows.

#### Scenario: Gesture acts in simulation mode
- **WHEN** simulation mode is active and a gesture is confirmed
- **THEN** the system displays the simulated action and state change without modifying system media state

### Requirement: Startup errors and shutdown
The system SHALL show a clear error when the camera, recognition model, or required Windows audio control cannot be initialized. It SHALL exit when the user presses `Esc` or `Q` and SHALL release the camera and window resources.

#### Scenario: Required resource is unavailable
- **WHEN** startup cannot initialize a required camera, model, or audio component
- **THEN** the system reports which component failed and exits without an unhandled traceback as the primary user message

#### Scenario: User closes the application
- **WHEN** the user presses `Esc` or `Q`
- **THEN** the system stops processing and releases acquired camera and display resources

### Requirement: Optional track navigation
If track navigation is enabled, the system SHALL map a qualified index-only horizontal swipe to the corresponding Windows previous-track or next-track command using the same cooldown and re-arm rules as other actions.

#### Scenario: Horizontal track swipe is enabled
- **WHEN** track navigation is enabled and a stable index-only gesture completes a clear right or left swipe
- **THEN** the system sends exactly one next-track or previous-track command respectively

