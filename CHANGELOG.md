# Changelog

## Versioning

| Change | Bump |
| --- | --- |
| New robot generation (Ver.3 → Ver.4) | Major |
| New constant or function | Minor |
| Changed physical value — joint limits, motor specs, gains, policy joint order | Minor |
| Removed or renamed public name, after one minor release that warns (`DeprecationWarning`) | Minor |
| Bug fix, no behavior change | Patch |

The major version is the robot generation, and each major holds only that generation: 3.x serves Ver.3 alone. An older robot uses the last release of its own major (Ver.2: `v2.8.0`); old models and their data are kept in robonex-description, not in the SDK. A physical value breaks no API
but changes how the real robot moves, so it is never a patch.

Bump `pyproject.toml` `version` and `__init__.__version__` in the same commit as the tag.

<br>

## 3.6.0 — 2027-01-01

**Ankle joint limits widened to the measured range (user decision). Other limits, motor specs and gains are unchanged. The IMU module builds from robonex_sdk `v3.6.0`, pinned by commit.**

Degrees, each motor's own sign:

| ID | Joint | 3.5.0 command | 3.6.0 command | 3.5.0 stop | 3.6.0 stop |
| --- | --- | --- | --- | --- | --- |
| 5 | left_ankle_upper | −37.6 … +29.0 | **−39.5** … +29.0 | −38.6 … +31.2 | **−40.5** … +31.2 |
| 6 | left_ankle_lower | −34.0 … +27.1 | **−41.3 … +32.1** | −36.2 … +28.1 | **−42.3 … +33.1** |
| 11 | right_ankle_upper | −29.0 … +37.6 | −29.0 … **+39.5** | −31.2 … +38.6 | −31.2 … **+40.5** |
| 12 | right_ankle_lower | −27.1 … +34.0 | **−32.1 … +41.3** | −28.1 … +36.2 | **−33.1 … +42.3** |

- Command = furthest measured end of the tighter foot − 1°, mirrored (hand scans 2026-11-17 and 2026-12-30); stop = command + 1°. The
  upper-motor toe-up side keeps 29.0 / 31.2: walking reached 30.7 there, further than the hand scans.
- The ends of the two ankle motors depend on each other, so the box corners are not all reachable. The 12° coupled foot-roll clip is
  unchanged and stays mandatory.
- Provisional until both feet are scanned again with paired angles.
- Changes the policy contract: policies exported for 3.5.0 need 3.5.0.

<br>

## 3.5.0 — 2026-12-03

**RS10P (IDs 17 / 22, shoulder roll) MIT gain ranges: kp 0–500 → 0–5000, kd 0–5 → 0–100. The IMU module builds from robonex_sdk `v3.5.0`, pinned by commit.**

`MOTOR_SPECS["rs10p"]` encoded kp and kd over the RS02 ranges, so the motor applied about 10× the commanded kp. Bench decode on ID 22
(2026-12-03, arm attached): applied kp / commanded kp 9.22 and 9.79 in two step runs; kd sweep 22–25× the commanded kd,
which rules out 0–5 and fits 0–100 (the newer RobStride manual). Other motor models are unchanged.

<br>

## 3.4.0 — 2026-12-03

**Same values as robonex_sdk 3.4.0: arm and neck joint limits from the 2026-12-03 bench scans (user decisions), the
wrist hardware name that matches the robot model, and two constants. Leg limits, motor specs and gains are unchanged.
The IMU module builds from robonex_sdk `v3.4.0`, pinned by commit.**

Changed values (`AUXILIARY_JOINTS`, degrees; right arm = left arm mirrored):

| ID | Joint | 3.3.0 | 3.4.0 |
| --- | --- | --- | --- |
| 16 / 21 | shoulder_pitch | −100 … +100 | −85 … +175 / −175 … +85 |
| 17 / 22 | shoulder_roll | −45 … +7.7 / −7.7 … +45 | −88 … +3 / −3 … +88 |
| 18 / 23 | shoulder_yaw | −29 … +45 / −45 … +29 | −88 … +84 / −84 … +88 |
| 19 / 24 | elbow | −35 … +34.7 / −34.7 … +35 | −106 … +38 / −38 … +106 |
| 20 / 25 | wrist_roll | −45 … +45 | −180 … +180 |
| 26 | neck_yaw | −30 … +30 | −90 … +90 |
| 27 | neck_pitch | −18.6 … +33.9 | −15 … +39 |

Arm limits sit 5° inside the hand-measured left-arm stops; wrists and neck are the user's chosen ranges. They are
single-joint ranges: some arm poses inside them still touch the body.

Renamed: IDs 20 / 25 are `left_wrist_roll` / `right_wrist_roll` (the robot model's joint name). The old
`left_wrist_yaw` / `right_wrist_yaw` still resolve through `MOTOR_BY_HARDWARE_NAME` (`HARDWARE_NAME_ALIASES`).

Added: `CAN_BITRATE` (1 Mbit/s), `SPINNING_RATED_TORQUE` (RS02 6 N·m, RS03 20 N·m), `MOTOR_BY_HARDWARE_NAME`,
`HARDWARE_NAME_ALIASES`.

<br>

## 3.3.0 — 2026-12-01

**Same fixes as robonex_sdk 3.3.0 (independent review, 18 findings), the N100 raw-frame timing, and clean-up from the
performance survey. No value changes. The IMU module builds from robonex_sdk `v3.3.0`, pinned by commit.**

Behaviour changes, all toward refusing bad input:
- `exceeds_joint_limit` / `exceeds_stop_limit`: a NaN position counts as exceeded; a non-finite margin raises.
- `Motor.set_active_report` sends `01 02 03 04 05 06 F_CMD 00` (manual, type 24). Not yet confirmed on a motor.
- `Motor` raises `ValueError` for a motor ID outside 1–254.
- `FeedbackHub.route` returns `None` for a rejected (short) frame; `poll_feedback` keeps waiting past it.
- `clip_foot_roll` raises `ValueError` for non-finite inputs, `limit <= 0` or `iterations < 1`.
- `bus_map()` returns a copy.
- `sensors.n100`: `latest()` returns `None` once the reader stopped; `DriverConfig(read_timeout_ms < 1)` raises;
  `wait_for_sample` rejects NaN, clamps `inf`, rounds sub-millisecond waits up.

Added:
- `sensors.n100.ImuSample.raw_device_timestamp_us`, `raw_host_timestamp_ns`, `raw_frames`.
- `decode_feedback_fault_bits`, `FEEDBACK_FAULT_BIT_NAMES`, `decode_fault_status_bits`, `FAULT_STATUS_BIT_NAMES`;
  `decode_fault_bits` warns (`DeprecationWarning`).

Faster start-up: `import robonex_sdk_py` loads submodules on first use (`import robonex_sdk_py.robstride.protocol` 91 ms → 0.3 ms). `Motor.control` lost an unreachable fallback, the numpy foot-roll path uses `minimum`/`maximum` (3.5× faster for 0-d input, bit-identical), `VELOCITY_LIMIT` is a literal table equal to the C++ one, and `n100_config` takes its port and baud rate from `sensors.imu`.

<br>

## 3.2.1 — 2026-12-01

**Text fixes only, no behaviour change.**

- `Motor` without python-can now says `install robonex-sdk-python[can]` (it still named robonex-common).
- README: install without the `can` extra in Isaac Sim / Isaac Lab environments; python-can upgrades `packaging` and
  breaks the isaacsim-core / isaaclab pins (seen in the laptop isaacsim env, robonex_rl_lab lead, 2026-12-01).

<br>

## 3.2.0 — 2026-12-01

**Motor armature (rotor inertia reflected at the output) joins the motor specs (user, 2026-12-01: values that are not
training settings belong in the SDK). Values are the RobStride RS-series specification (2026-10-09; rs02 p11, rs03,
rs00 p3, rs05 p27, rs10p p35) and equal robonex-common 2.8.0 `MOTOR_PHYSICS` armature. Friction values stay out (no
official value).**

- `robstride.specs.ARMATURE` (also top-level `ARMATURE`): rs02 0.0042, rs03 0.02, rs05 0.0007, rs00 0.001, rs10p 0.00625 kg·m². The IMU build fetches `robonex_sdk` `v3.2.0`.
- robonex-description, robonex_rl_lab and robstride-motor-test read it from the SDK instead of their own copies.

<br>

## 3.1.0 — 2026-12-01

**The N100 IMU module joins the Python SDK (user, 2026-12-01): `robonex_sdk_py.sensors.n100` wraps the C++ SDK
`robonex_sdk` 3.1.0 N100 driver, compiled during the install (scikit-build-core, pybind11). It replaces the two identical
`n100_binding.cpp` copies built by robonex-deploy and robstride-motor-test; its API and results equal theirs (names,
600 CRC values, 300 quaternion/gravity cases, defaults, sample and stats fields compared).**

- `robonex_sdk_py.sensors.n100`: `ImuDriver`, `DriverConfig`, `ImuSample`, `DriverStats`, `Vec3`, `Quat`, `Euler`,
  `crc8`, `crc16`, `to_euler`, `projected_gravity`.
- The build fetches `robonex_sdk` `v3.1.0` from GitHub; `ROBONEX_SDK_SOURCE_DIR` points it at a local checkout instead.
  A C++17 compiler and git are needed to install.
- `robonex_sdk_py.sensors.n100_config`: the N100 output-rate tool from imu-n100-test `scripts/n100_config.py`,
  unchanged (`python3 -m robonex_sdk_py.sensors.n100_config`); imu-n100-test is deleted by the user.
- `tests/sensors/test_n100.py`, `tests/sensors/test_n100_config.py`.

<br>

## 3.0.0 — 2026-12-01

**Python SDK for the Ver.3 robot, hardware and safety only — the same scope and values as the C++ SDK `robonex_sdk`
3.0.0. robonex-common 2.8.0 (`f21da50`) becomes `robonex_sdk_python` (import `robonex_sdk_py`), laid out after
unitree_sdk2_python. Ver.2 stays on the 2.x tags (`v2.8.0`, package `robonex-common`), kept in this repository. Every
hardware value equals 2.8.0. The source hash changes.**

- Distribution `robonex-sdk-python`, import `robonex_sdk_py`; numpy is a dependency, python-can the extra `can`.
- Modules: `robstride.protocol`, `robstride.motor` (`Motor`, `FeedbackHub`, `drain`), `robstride.specs`, `robot.joints`
  (motor table by ID: hardware name, motor model, group, command limits), `robot.buses`, `robot.robot` (`Robot`,
  `FootRollClip`, `validate_robot`), `robot.robots` (`ROBOTS`, `get_robot`), `ver3.robot` (`VER3`: motor IDs, measured
  leg stop limits, foot-roll clip by motor ID), `safety.limits` (`joint_limit_for`, `stop_limit_for`, `exceeds_*`; by
  motor ID, `robot="ver3"`), `safety.foot_roll`, `sensors.imu`.
- Removed (user, 2026-12-01; the 3.0.0 snapshot with these parts is parked in `~/humanoid_project/tmp/
  robonex_sdk_python_training` until robonex_rl_lab, robonex-deploy, robonex-description and robstride-motor-test take
  them over): training settings (model joint names, `POLICY_JOINT_ORDER`, default and lean25 pose, action
  normalization / scales / clips, joint gains, `MOTOR_PHYSICS`, `ACTUATOR_PARAMETERS`, passive joints, hold pose,
  `RobotModel`, `robot_model`, `action_pose`), the policy manifest and runtime (`policy.contract`, `policy.runtime`; to
  deploy), repository helpers (`utils.paths`); Ver.2; the robot identity file; the RS10P block (the RS10P kp/kd range is
  still unverified, the spec keeps kp 0–500 / kd 0–5); the placeholder-limit consent gate (no arm policy is deployed
  before the arm and neck limits are measured; the limit values stay); the project bootstrap `setup/`.
- Consumers pin `robonex-sdk-python @ git+https://github.com/Humanoid-Project/robonex_sdk_python.git@v3.0.0`.

<br>

## 2.8.0 — 2026-11-29

**Arm and neck limits from the CAD, RS10P blocked, official armature, RS05 rated torque (user decisions 2026-11-29).
Leg values, gains, names and the policy contract are unchanged; source hash changes (re-export, no retrain).**

- Arm and neck command limits are the CAD single-joint self-collision-free ranges (robonex-description lead, armrange.md,
  0.5 mm contact rule, every other joint at 0) until the stops are measured on the robot: shoulder roll inward 7.7° (17: −45..+7.7, 22: −7.7..+45),
  shoulder yaw inward 29.0° (18: −29.0..+45, 23: −45..+29.0), elbow −35..+34.7 (19) / −34.7..+35 (24; elbow down
  kept at the conservative 35° that holds with the arm swung back 30–35°, not the 76.7° of the hanging arm), neck pitch
  −18.6..+33.9 (27). The outward sides of roll and yaw, shoulder pitch (16, 21 ±100°), wrist (20, 25 ±45°) and neck yaw
  (26 ±30°) have no CAD contact over a full turn and keep their placeholders. Left and right are sign mirrors. The
  elbow-up and neck-up edges are grazing (≈ 1–2° wider than at a 1 mm gap); parent–child mechanical stops, cables and
  axis signs on the real robot are not checked. No margin is subtracted (the 2.4.0 leg limits used measured stop − 1°;
  these are first CAD contact at a 0.5 mm point-sampled gap); every one of them stays consent-gated. The box is not
  collision-free in every combination: in the coupled grid the forearm meets the upper arm at elbow +30° (L; −30° R)
  when shoulder yaw is −15..−5° (L), and the 0.4 mm resample puts R elbow down at −34.5° and neck down at −18.2°.
- `limit_status(id)` gives `cad` for 17, 18, 19, 22, 23, 24, 27 (`CAD_LIMIT_MOTOR_IDS`) and `placeholder` for the
  full-turn joints. Every one of IDs 16–27 is still unmeasured, so `PLACEHOLDER_LIMIT_MOTOR_IDS`,
  `placeholder_motor_ids` and `require_placeholder_consent` keep gating all of them.
- RS10P (shoulder roll, IDs 17 / 22) is blocked until its MIT kp/kd decode range is settled (English manual 0–500 /
  0–5, newer Chinese manuals 0–5000 / 0–100; a wrong range scales the gains 10× / 20×): `BLOCKED_MOTOR_MODELS`,
  `BLOCKED_MOTOR_IDS`, `MotorBlockedError`. `Motor` refuses to send anything to an RS10P except stop, parameter read and
  device-ID query (the block is by motor model; a spec named otherwise is not blocked). Tools that build frames
  themselves (zero, save, CAN-ID change, raw gains) must call `require_not_blocked(ids)` (unknown ID → `ValueError`).
- `MOTOR_PHYSICS` adds the official output-side inertia (RobStride RS-series spec 2026-10-09): rs00 0.001 (p3), rs05
  0.0007 (p27), rs10p 0.00625 kg·m² (p35); friction 0 as for rs02/rs03 (no official value). `ACTUATOR_PARAMETERS`
  stays leg-only (rs02, rs03), unchanged.
- `RATED_TORQUE["rs05"]` = 1.2 N·m, the standstill rating (spec p29), like the other models (was 1.6, the rotating
  rating).

<br>

## 2.7.0 — 2026-11-28

**Fixes and shared rules from the 2026-11-28 open-items audit (user decisions 2026-11-28). Action values and the
accepted ver2/ver3 manifests are unchanged; source hash changes (re-export, no retrain).**

- `Motor.read_parameter` returns `None` when the type-17 reply carries the fail status (ID bits 23-16 = 01, manual
  "parameter read"); 2.6.0 returned the reply's zero payload as a value, so a failed `0x3022` read looked like
  "no fault" and a failed mechPos read looked like 0.0 rad (deploy zero-position preflight, `set_motor_pose` ramp start).
- `PolicyContract.validate` refuses NaN or infinity in offsets, scales, target clips, `runner_action_clip`, `policy_hz`
  and the foot-roll fields; parses `observation_terms` (`name:size` / `name:sizexhistory`, one history length, size and
  history >= 1) and refuses a sum that differs from `observation_size`. New `parse_observation_terms`, also used by
  `ObservationHistory.from_contract` (same messages). A passive joint in `joint_order` now gets the specific
  "passive closed-loop" message (the branch was unreachable).
- Placeholder limits and one consent rule (user: 16/21/27 are placeholders too): `PLACEHOLDER_LIMIT_MOTOR_IDS` = 16-27
  (every arm and head motor), `limit_status(motor_id)` -> `measured` (legs) / `placeholder`,
  `placeholder_motor_ids(ids)`, `require_placeholder_consent(ids, allowed)` raising `PlaceholderLimitError` unless
  `allowed`; the flag every motion tool uses is `PLACEHOLDER_CONSENT_FLAG` = `--allow-placeholder-limits`.
- Robot identity reader (`identity.py`): `ROBOT_IDENTITY_ENV` (`ROBONEX_ROBOT_MODEL_FILE`), `ROBOT_IDENTITY_FILE`
  (`~/.config/robonex/robot_model`), `identity_path()`, `read_identity(path=None)` (missing or empty -> `None`;
  unreadable, a directory or not UTF-8 -> `IdentityError` with the path), `require_identity(path=None)` (no file ->
  `IdentityError`, for tools that must refuse to move motors without one). It does not choose a fallback.
- `bus_map()` raises `BusMapError` (a `ValueError`) with the path for bad JSON, a non-object, an unreadable file, unknown
  groups or bad channels (bad JSON was a raw `JSONDecodeError`). It still raises at import; a missing file still means
  the defaults.
- `gait_phase_at(..., command=None, deadband=GAIT_COMMAND_DEADBAND)`: with a command whose norm is not > 0.05 (NaN included) the clock is
  (0, 0), as in training (`norm > command_deadband` 0.05); `command=None` is bit-identical to 2.6.0.
- `git_dirty(path)`: tracked or staged changes (untracked files ignored).
- Overtemperature label: `FAULT_BIT_NAMES[0]` says 135 C for RS02/RS05 and 145 C for RS00/RS03/RS10P (was 145 C for
  all); `OVERTEMP_FAULT_C` per motor model and `decode_fault_bits(value, motor_model=None)`.
- Import checks: a hold table covers every auxiliary motor or none; passive joints complete and unique; foot-roll pairs
  are exactly the ankle motors (5, 6, +1) and (11, 12, -1); stop limits cover every actuated joint; ver3 leg values
  equal ver2_edu by motor ID.
- Callers to update in their repos: deploy and motor-test use `require_placeholder_consent` with the flag (one rule),
  motor-test refuses to move motors without an identity file (`require_identity`), the three gait-mask copies can pass
  `command=`, the exporter can refuse a dirty tree with `git_dirty`.

<br>

## 2.6.0 — 2026-11-28

**New robot model `ver3` (Ver.3, G1-format joint names; user decision 2026-11-27). ver2 is unchanged.** Same motors,
IDs, CAN groups, limits, stops, default pose, foot-roll clip and gains as ver2, with the names of robonex-description
`ver3/ver3_constants.json`: `l_`/`r_` → `left_`/`right_`, `wrist_yaw` → `wrist_roll` (IDs 20 / 25), neck names
unchanged. Policy joint order `VER3_POLICY_JOINT_ORDER` is the ver2 order through motor IDs (Isaac articulation order).
Passive joints `<side>_knee_joint`, `<side>_knee_coupler_joint`, `<side>_ankle_roll_joint`, `<side>_ankle_pitch_joint`.

- New names: `VER3`, `VER3_MODELS`, `VER3_NAME_BY_ID`, `VER3_POLICY_JOINT_ORDER`, `VER3_PASSIVE_CLOSED_LOOP_JOINTS`,
  `control_gains(model)`; `RobotModel` fields `names_by_id`, `policy_joint_order`, `passive_joints`, `hold_joint_pos`
  and methods `motor_id_for`, `hold_joint_pos_by_id`. `ver3.hold_joint_pos` holds the 10 arm and 2 neck motors at 0
  (URDF zero: arms down, elbows 90°, forearms forward).
- `robot_model("ver3")`, `joint_limit_for` / `stop_limit_for` / `action_normalization(model="ver3")` and
  `PolicyContract` with `robot_model: "ver3"` work by name per model. A ver3 manifest must use the ver3 names and order; ver2 names
  are refused there and ver3 names under ver2.
- **`ver3` is deliberately not in `ROBOT_MODELS`, `LEG_PROFILES`, `VARIANTS` or `VARIANT_MOTOR_IDS`.** Callers iterate
  them with ver2 names (walking `export_policy_manifest.infer_robot_model`) or infer the model from limits by ID (deploy
  `safety.py`), where ver3 would raise `KeyError` or make the match ambiguous. A deploy robot identity `ver3` is still
  refused. Each repo adds ver3 explicitly when it supports it.
- Arm and neck limits stay the by-ID placeholders (`MOTOR_LIMITS_BY_ID`); no sign field (motor angle = URDF joint angle).
  The ver3 elbow zero differs from ver2's: the elbow motors must be zeroed in the ver3 pose before a ver3 deploy.
- ver2: every public name and value, every limit / normalization / contract result and 20 000 pipeline steps are equal
  to 2.5.0. Only the "unknown robot model" message now also lists `ver3`. The source hash changes: manifests exported
  with 2.5.0 must be re-exported (not retrained) for a deploy pinned to 2.6.0.

<br>

## 2.5.0 — 2026-11-26

**Neck motor IDs swapped (user, 2026-11-26): `neck_yaw_joint` is ID 26, `neck_pitch_joint` is ID 27** (was 26 pitch,
27 yaw since 2.0.0). Names, motor model (rs05), group `head` (26–28, 28 reserved), CAN bus `can4`, limits (pitch
±1.27409 rad, yaw ±0.523599 rad placeholder) and gains (20 / 1 placeholder) move with the joint. `AUXILIARY_JOINTS`
stays in ID order, so its last two entries change places; `VARIANT_MOTOR_IDS`, `ALL_MOTORS` size and the 12-leg policy
contract (IDs 1–12, `POLICY_JOINT_ORDER`, limits, default pose) are unchanged. The source hash changes: manifests exported
with 2.4.x must be re-exported (not retrained) for a deploy pinned to 2.5.0. Code or tools that address a neck motor by
number (deploy bench tools and tests, motor-test commands) must use 26 = yaw, 27 = pitch.

<br>

## 2.4.1 — 2026-11-22

**Non-finite motor commands are refused (bug fix, no change for finite values).** Up to 2.4.0, `clamp` and
`float_to_uint` turned NaN and +inf into the upper bound and -inf into the lower bound, so a NaN position, velocity,
gain or torque was sent to the motor as a full-scale value. Now both raise `ValueError("non-finite value ...")`, and
`Motor.control` sends nothing when any field is non-finite. `Motor.write_parameter_f32` refuses NaN and inf the same way.
Finite values give the same results as 2.4.0, bit for bit, at the same speed: the check runs only when a value is at or
past a bound. The policy contract is unchanged; the source hash changes, so manifests exported with 2.4.0 must be
re-exported (not retrained) for a deploy pinned to 2.4.1, and code that checks `__version__` moves with it.

<br>

## 2.4.0 — 2026-11-18

**Joint limits from the 2026-11-17 measurement of the Ver.2-4 robot, split into command limits and stop limits
(policy contract change, retraining needed).** The robot was hung on the stand and every leg motor moved by hand to
its mechanical stops (user, 2026-11-17: the Ver.2-4 structure changed, so these measured stops replace the CAD-derived
limits). One number per joint used to serve both the policy clip and the real-hardware emergency stop; it is now two:

- **Command limit** (`JointSpec.lower` / `upper`, `JOINT_LIMITS_BY_NAME`, `RobotModel.joint_limits`): command clip,
  action scale, URDF / MJCF / Isaac limits, `PolicyContract`. Changed for all 12 leg joints.
- **Stop limit** (new): the measured mechanical stop. Used only by stop checks on the real robot (deploy runtime stop,
  motor-test guards). Not part of the policy contract; changing it later needs no retraining.
- Invariant, checked on `import robonex_common`: every command limit lies inside its stop limit.

| Name | What |
| --- | --- |
| `STOP_LIMITS_DEG`, `STOP_LIMITS_BY_NAME` | stop limits in degrees and radians, by model joint name, all 12 leg joints |
| `RobotModel.stop_limits`, `RobotModel.stop_limits_by_id()` | the table per robot model |
| `stop_limit_for(motor_id, margin=0.0, model="ver2")` | `(lower + margin, upper - margin)`; motors outside the leg profile fall back to their motor limits |
| `exceeds_stop_limit(position, motor_id, margin=0.0, model="ver2")` | `position <= lower or position >= upper` |

`joint_limit_for` / `exceeds_joint_limit` keep meaning "command limit".

Values in degrees, left leg (right leg mirrored by negation), each motor's own sign; crank angles for the knee and the
ankles:

| Joint | 2.3.x limit | 2.4.0 command limit | 2.4.0 stop limit | Source |
| --- | --- | --- | --- | --- |
| hip_yaw | −48.0 / +48.0 | **−45.8 / +43.5** | −46.8 / +44.5 | measured stop, tighter leg; command = stop − 1° |
| hip_pitch | −95.0 / +95.0 | **−88.2 / +112.8** | −89.2 / +113.8 | same |
| hip_roll | −120.0 / +10.0 | **−144.0 / +12.9** | −145.0 / +13.9 | same |
| knee_pitch | −46.0 / 0.0 | **−62.6 / 0.0** | −63.6 / +4.2 | flexion: stop − 1°; straight end stays 0 (below) |
| ankle_upper | −16.0 / +50.0 | **−37.6 / +29.0** | −38.6 / +31.2 | −: partner-held stop − 1°; +: walking maximum − 1° |
| ankle_lower | −50.0 / +30.0 | **−34.0 / +27.1** | −36.2 / +28.1 | −: walking minimum − 1°; +: partner-held stop − 1° |

- Stops are the tighter of the two legs, rounded inward to 0.1°. Data:
  `departments/humanoid/data/hardware/2026-11-17_joint-limits/` (hips and knee 205340 / 205851, ankles partner-held
  210814 / 210913).
- **Knee straight end: command 0, stop +4.2.** A command limit of +3.2 leaves 3° of crank to the four-bar dead centre
  (+6.17°); in the closed-loop MuJoCo model a 15 N·m hyperextension torque then snaps the knee through it (40 N·m with
  the limit at 0).
- **Ankles: a box around a coupled region.** The ankle cranks' reachable set is not a per-crank box: in the 2026-11-17
  walking run (W190) the robot reached ankle_upper +30.0 and ankle_lower −35.1 while the partner-held single-crank
  stops are +22.7 and −30.2. The command box takes the walking extremes minus 1° on those two sides, so `home` and
  `lean25` normalise with the near fence at 3σ. Ankle stop limits: on the sides the walking run reached (upper +,
  lower −) the run's extreme over both legs + 1°, rounded outward to 0.1° (+31.2, −36.2); on the other sides
  command − 1° (−38.6, +28.1). The whole W190 run stays inside them (smallest margin 1.0°), which the hand-measured
  single-crank stops would not allow. A target of upper +28 at lower 0 still lies past the real stop.
  The 12° coupled foot-roll clip is unchanged and stays mandatory: it removes the same-sign corners of the box, where
  the rod ends exceed their 15° limit.
- Stops depend on each motor's zero calibration: re-zeroing a motor invalidates its row.

Policy contract (left; right mirrored; margin 0.01 rad):

| Joint | `ACTION_SCALE_RAD` 2.3.x | 2.4.0 | target clip 2.3.x (rad) | 2.4.0 (rad) |
| --- | --- | --- | --- | --- |
| hip_yaw | 0.25 | **0.24974** | −0.827758 / +0.827758 | −0.789361 / +0.749218 |
| hip_pitch | 0.25 | 0.25 | −1.648063 / +1.648063 | −1.52938 / +1.958731 |
| hip_roll | 0.148886 | **0.178806** | −2.084395 / +0.164533 | −2.503274 / +0.215147 |
| knee_pitch | 0.075494 | 0.075494 | −0.792851 / −0.01 | −1.082576 / −0.01 |
| ankle_upper | 0.169625 | **0.085508** | −0.269253 / +0.862665 | −0.646244 / +0.496145 |
| ankle_lower | 0.211194 | **0.118109** | −0.862665 / +0.513599 | −0.583412 / +0.462984 |

**Every manifest exported before 2.4.0 fails `PolicyContract.validate()`: policies must be retrained** on the
matching robonex-description rebuild (URDF, MJCF and Isaac limits from these command limits). Default poses, the
foot-roll clip and the joint order are unchanged. The source hash changes as with every release.

<br>

## 2.3.1 — 2026-11-17

**Faster hot paths, same results (no behavior change).** Every function returns the same values, types and errors as
2.3.0; `tests/test_fast_paths.py` compares each fast path with the 2.3.0 form bit for bit. The source hash changes, so
a manifest exported with 2.3.0 fails the `common_sha256` check of a deploy pinned to 2.3.1: move training and deploy
to 2.3.1 together.

| Function | 2.3.0 | 2.3.1 | Change |
| --- | --- | --- | --- |
| `clip_foot_roll` (one ankle pair) | 63 µs | 2.8 µs | plain-float path for scalar inputs; the numpy body stays as `_clip_foot_roll_numpy` and takes every other input |
| `ActionPipeline.apply` | 138 µs | 17 µs | through `clip_foot_roll` |
| `ObservationHistory.append` / `.observation` | 5.0 / 7.0 µs | 1.2 / 2.3 µs | one copy instead of `np.roll`; cached term-major index |
| `Motor.control` × 12 | 36 µs | 24 µs | `float_to_uint` without nested calls; `struct` packing |
| `FeedbackHub.route` × 12 | 17 µs | 11 µs | inlined id test and feedback decoding |
| `joint_limit_for` | 1.1 µs | 0.3 µs | no per-call id table |

Laptop CPU, Python 3.10, numpy 2.2.6. `clip_foot_roll` uses the numpy body whenever an input is not a plain `float` /
`np.float64`, a bound or the limit is zero, a value is not finite, or `np.geterr()["under"]` is not `"ignore"`.

<br>

## 2.3.0 — 2026-11-15

**Knee linkage of the corrected Ver.2-4 model: 100 mm knee crank (policy contract change).** The first Ver.2-4 package
carried the Ver.2-3 70 mm crank by mistake (user, 2026-11-15); 2.1.0 and 2.2.0 knee values belong to that model and do
not describe the robot. A manifest exported with an earlier version fails `PolicyContract.validate()` here.

| Value (left; right mirrored) | 2.2.0 | 2.3.0 |
| --- | --- | --- |
| `l_knee_pitch_joint` limits | −1.012291 / +0.087266 rad (−58° / +5°) | **−0.802851 / 0 rad (−46° / 0°)** |
| knee output range | −42.7° / +5.2° | −54.2° / 0° |
| `DEFAULT_JOINT_POS` knee crank (knee output 0.35 rad, unchanged) | ∓0.3961936767101065 | **∓0.23648024059811287** (−13.55°) |
| `DEFAULT_JOINT_POS_LEAN25` knee crank | ∓0.3961936767101065 | ∓0.23648024059811287 |
| `ACTION_SCALE_RAD` knee | 0.15782 | **0.075494** |
| knee target clip (margin 0.01) | −1.002291 / +0.077266 | −0.792851 / −0.01 |

Knee four-bar: crank 100.00, coupler 134.00, rocker 92.43, ground 175.00 mm; knee/crank ratio 1.87 at zero and 1.26 at
the default pose; dead centres at crank +6.15° and −80.1°. Exact-mesh contact from crank +1.75° (coupler on the crank
arm) and −48.6° (coupler on the knee_link pin boss). The upper limit is the straight leg.

**The zero pose now sits on the knee limit.** `joint_limit_for` / `exceeds_joint_limit` with the default 0.05 rad margin
report a knee reading above −0.05 rad (−2.9°) as outside its limit, so bench scripts that check the start pose refuse a
straight knee. Every other limit, the hip and ankle default cranks, the foot-roll clip and the joint order are unchanged.

<br>

## 2.2.0 — 2026-11-15

**Knee crank limits from an exact-mesh sweep (policy contract change).** Minor bump by the versioning table (changed
physical value), but it changes the knee action scale and target clip: a manifest exported with an earlier version fails
`PolicyContract.validate()` here; run such a policy with the robonex-common version it was exported with.

| Value (left; right mirrored) | 2.1.0 | 2.2.0 |
| --- | --- | --- |
| `l_knee_pitch_joint` limits | −1.22173 / +0.174533 rad (−70° / +10°) | **−1.012291 / +0.087266 rad (−58° / +5°)** |
| knee output range | −47.10° / +10.96° | −42.7° / +5.2° |
| `ACTION_SCALE_RAD` knee | 0.186909 | **0.15782** |
| knee target clip (margin 0.01) | −1.21173 / +0.164533 | −1.002291 / +0.077266 |

Reason (user, 2026-11-15: knee only, the other joints keep their limits): on the Ver.2-4 meshes the knee coupler touches
the knee crank arm from crank +7.3° and the knee_link pin boss from crank −60.1°; 2° margin. Isaac converts with
self-collision off, so the limit is the only guard. The default pose (crank ∓0.396194 rad, −22.7°) stays inside.
Every other limit, the default pose, the foot-roll clip and the joint order are unchanged.

<br>

## 2.1.0 — 2026-11-14

**New default standing pose (policy contract change).** Minor bump by the versioning table (changed physical value), but it
breaks the policy contract: `DEFAULT_JOINT_POS` is the action offset and the `joint_pos_rel` reference, and the action
scales follow from it. A manifest exported with an earlier version fails `PolicyContract.validate()` here; run such a
policy with the robonex-common version it was exported with.

| Value | 2.0.0 | 2.1.0 |
| --- | --- | --- |
| output pose (hip pitch / knee / ankle pitch) | 0.1 / 0.2967 / 0.1967 rad | **0.13 / 0.35 / 0.22 rad** (7.45° / 20.05° / 12.61°) |
| `DEFAULT_JOINT_POS` hip pitch | ±0.1 | ±0.13 |
| `DEFAULT_JOINT_POS` knee crank | ∓0.3298656951565011 | ∓0.3961936767101065 |
| `DEFAULT_JOINT_POS` ankle upper / lower crank | ±0.21255773798848565 / ∓0.2038048914121279 | ±0.23962121825843782 / ∓0.22908552614940247 |
| `ACTION_SCALE_RAD` knee / ankle upper / ankle lower | 0.1648 / 0.160604 / 0.219621 | 0.186909 / 0.169625 / 0.211194 |
| `DEFAULT_JOINT_POS_LEAN25` (home with the ankles +2.5° and the hip pitch −2.5°) | on the old home | re-solved on the new home: hip ±0.08636676870014176, ankle ±0.29151699454209923 / ∓0.27714610722190014 |

Cranks solved on the robonex-description Ver.2-4 model (`ver2/ver2_constants.json` `default_actuated_pos`); limits,
foot-roll clip, joint order and every other value are unchanged. Reason: knee action range and ankle cranks better
centred, more vertical leg authority, same centre-of-mass position over the foot (37.7 mm ahead of the ankle axes).

<br>

## 2.0.0 — 2026-11-10

**One robot model, new motor IDs, arm and neck motors.** Major bump: the variants `ver2_pro` / `ver2_max`, the constants
`VER2_PRO` / `VER2_MAX` and the IDs of every head and arm motor changed. The 12-leg policy contract is unchanged (IDs 1–12,
`POLICY_JOINT_ORDER`, limits, default poses, foot-roll clip, action normalisation).

| Group | IDs | Joints | Motor |
| --- | --- | --- | --- |
| waist | 13–15 | reserved, no motor | - |
| left_arm | 16–20 | `l_shoulder_pitch/roll/yaw_joint`, `l_elbow_joint`, `l_wrist_yaw_joint` | rs02, rs10p, rs00, rs00, rs05 |
| right_arm | 21–25 | `r_…` mirror | rs02, rs10p, rs00, rs00, rs05 |
| head | 26–28 | `neck_pitch_joint`, `neck_yaw_joint`, 28 reserved | rs05, rs05 |

- `joints.py`: `AUXILIARY_JOINTS` as above (was head 13, arms 15–18 / 20–23, all rs02); `GROUP_ID_RANGES` adds `waist`;
  `VARIANT_MOTOR_IDS = {"ver2": 1–12, 16–27}`; new `LEGACY_VARIANT_NAMES` (`ver2_edu` → `ver2`) and `canonical_variant()`;
  `motors_for_variant()` accepts the legacy name.
- `models.py`: `VARIANTS = {"ver2": VER2}`; `ROBOT_MODELS` / `LEG_PROFILES` keep the leg profile `ver2_edu` (`VER2_EDU`),
  which policies and manifests name; `VER2` shares it. `VER2_PRO` / `VER2_MAX` removed.
- `motors.py`: `MOTOR_SPECS` `rs00` (±33 rad/s, ±14 N·m) and `rs10p` (±13 rad/s, ±42 N·m), kp 500 / kd 5, from the CAN 2.0
  manuals; `RATED_TORQUE` (standstill continuous) rs00 3.6, rs10p 9.5; `PEAK_TORQUE` 14 / 42; `NO_LOAD_SPEED` 33.0 / 13.1;
  `JOINT_CONTROL_GAINS` `neck_yaw` (20, 1) and `wrist_yaw` (10, 0.5) placeholders.
- `limits.py`: default `model="ver2"`.
- Limits of the arm joints other than shoulder pitch, the wrist and neck yaw are placeholders (±45° / ±30°).

<br>

## 1.3.0 — 2026-10-13

**Named action poses.** Minor bump: new constants and functions, one optional manifest field; nothing renamed or removed. The
home contract is byte-identical to 1.2.0 (`DEFAULT_JOINT_POS`, `action_normalization()` without `pose`, scales, clips, foot-roll
clip), and a manifest without `action_pose` validates exactly as before.

- `joints.py`: `DEFAULT_JOINT_POS_LEAN25` — ankle passive pitch +2.5°, hip pitch −2.5° (trunk upright), knee unchanged;
  closed-loop solved on the ver2-3 model (cranks upper +2.925°, lower −2.726°; COM 60 mm ahead of the ankle axes vs 40 mm).
- `models.py`: `ACTION_POSES` (`lean25`), `action_pose(model, pose="home")`.
- `limits.py`: `action_normalization(..., pose="home")` moves only the offsets; scales and clips stay those of home.
- `policy.py`: `PolicyContract.action_pose` (default `home`; written to the manifest only when not `home`); validation checks
  the offsets against the named pose, so a lean policy is refused by 1.2.0 and a pose/offset mismatch is refused here.

The common source hash changes, so manifests exported against 1.2.0 must be re-exported before deploy with 1.3.0
(`verify_common_source`).

<br>

## 1.2.0 — 2026-09-30

**Head 13 (14 reserved for neck yaw, commented out until the motor exists), arms 15–18 / 20–23, per-variant motor sets.** Minor bump: new constants, functions and physical table
entries; nothing renamed or removed. The 12-joint policy contract is byte-identical to 1.1.0 (`ACTUATED_JOINTS`,
`POLICY_JOINT_ORDER`, `JOINT_BY_ID`, `CHANNEL_MOTOR_IDS`, `DEFAULT_JOINT_POS`, `action_normalization`,
`ACTION_SCALE_RAD`, `ACTUATOR_PARAMETERS`, `VER2_EDU` leg tables and foot-roll clip).

| Group | IDs | Joints | Motor | Default CAN | edu | pro | max |
| --- | --- | --- | --- | --- | :---: | :---: | :---: |
| left_leg | 1–6 | as 1.1.0 | rs02/rs03 | can0 | ✓ | ✓ | ✓ |
| right_leg | 7–12 | as 1.1.0 | rs02/rs03 | can1 | ✓ | ✓ | ✓ |
| head | 13 (14 reserved for neck yaw, no motor yet — commented out) | `neck_pitch_joint` | rs05 | can4 | 13 | 13 | 13 |
| left_arm | 15–18 | `l_shoulder_pitch/roll/yaw_joint`, `l_elbow_joint` | rs02 | can2 | - | ✓ | ✓ |
| right_arm | 20–23 | `r_shoulder_pitch/roll/yaw_joint`, `r_elbow_joint` | rs02 | can3 | - | ✓ | ✓ |
| - | 19 | unused | | | | | |

Head limit ±73° (±1.27409 rad) and shoulder pitch (IDs 15 and 20) ±100° (±1.745329 rad), set by the user on the bench
(2026-10-01; ID 20 asked, ID 15 mirrored); they were ±30° / ±45° placeholders.

**PLACEHOLDER values — not measured, do not trust on hardware:** other arm limits ±45° (±0.785398 rad), head gains
kp 20 / kd 1, arm gains kp 40 / kd 2 (open item H29).

- `joints.py`: `AUXILIARY_JOINTS` adds IDs 14–18 and 20–23 (table above); `GROUP_ID_RANGES` head 13–14, left_arm
  15–18, right_arm 20–23 (was 13 / 14–17 / 18–21). New `VARIANT_MOTOR_IDS` and `motors_for_variant(name)`.
  `ALL_CHANNEL_MOTOR_IDS` now spans five channels with the default bus map.
- `models.py`: `RobotModel` gains `motor_ids` and `leg_profile`. New `VER2_PRO`, `VER2_MAX` (same leg limits,
  default pose and foot-roll clip as `VER2_EDU`), `VARIANTS` (all three), `LEG_PROFILES` (alias of `ROBOT_MODELS`) and
  `leg_profile(name)`. `ROBOT_MODELS` stays at the leg-profile level (`ver2_edu` only), so callers that infer the
  profile from a checkpoint or a MuJoCo model by requiring exactly one match keep working unchanged.
  `robot_model(name)` resolves variant names too, so manifests and `joint_limit_for(..., model=)` accept
  `ver2_pro` / `ver2_max`.
- `motors.py`: `JOINT_CONTROL_GAINS` entries `neck_pitch`, `neck_yaw`, `shoulder_pitch`, `shoulder_roll`,
  `shoulder_yaw`, `elbow` (placeholders). `MOTOR_PHYSICS` unchanged (no `rs05`).
- `actuators.py`: `CONTROL_GAINS_BY_JOINT` covers every motor in `ALL_MOTORS` (was the 12 legs; ID 13 had no entry).
  `ACTUATOR_PARAMETERS` still lists only the 12 simulated leg joints.

<br>

## 1.1.0 — 2026-09-30

**Head motor and per-machine CAN channel map.** Minor bump: new constants and one new physical table
entry; the 12-joint policy contract (`ACTUATED_JOINTS`, `POLICY_JOINT_ORDER`, `RobotModel`) is unchanged.

- `motors.py`: `rs05` spec (MIT ranges ±12.57 rad, ±50 rad/s, ±5.5 N·m, kp 0–500, kd 0–5; rated 1.6, peak 5.5 N·m,
  no-load 50.3 rad/s). No `MOTOR_PHYSICS` entry (armature not measured), so `ACTUATOR_PARAMETERS` has no `rs05`.
- `joints.py`: `JointSpec.channel` is now a property derived from a new `group` field (`left_leg`, `right_leg`,
  `left_arm`, `right_arm`, `head`). `AUXILIARY_JOINTS` = ID 13 `neck_pitch_joint` (rs05, head, ±30° placeholder until
  measured), `ALL_MOTORS`, `MOTOR_BY_ID`, `MOTOR_LIMITS_BY_ID`, `GROUP_ID_RANGES` (legs 1–6 / 7–12, head 13, arms
  14–17 / 18–21 reserved), `motor_ids_by_channel()`, `ALL_CHANNEL_MOTOR_IDS`. `channel_for_motor_id` covers ID 13.
- `buses.py`: `DEFAULT_BUS_MAP` (`left_leg can0, right_leg can1, left_arm can2, right_arm can3, head can4`),
  overridden per machine by `~/.config/robonex/bus_map.json` (or the file named by `ROBONEX_BUS_MAP`).
- `limits.joint_limit_for` / `exceeds_joint_limit` fall back to `MOTOR_LIMITS_BY_ID` for motors outside the policy model.

<br>

## 1.0.0 — 2026-09-27

**Ver.2 edu only.** The Ver.1 robot is disassembled (user, 2026-09-27); Ver.1 survives only as a record in
`robonex-description/ver1/`. Major bump: public names removed and every physical value changed.

| Changed | Ver.1 (0.6.0 default) | Ver.2 edu (1.0.0) |
| --- | --- | --- |
| `ACTUATED_JOINTS` limits (left; right mirrored), deg | hip yaw ±95, pitch ±100, roll −123/+26, knee −86/+54, ankle upper/lower −35/+33 | hip yaw ±48, pitch ±95, roll −120/+10, knee −70/+10, ankle upper −16/+50, lower −50/+30 |
| `DEFAULT_JOINT_POS` knee, ankle upper, ankle lower (left), rad | −0.38578, 0.2056595, −0.2056595 | −0.3298657, 0.2125577, −0.2038049 |
| `ACTION_SCALE_RAD` knee, hip roll, ankle upper, ankle lower | 0.25, 0.152626, 0.1201, 0.131736 | 0.1648, 0.148886, 0.160604, 0.219621 |

- `joints.py` holds the Ver.2 edu table; `models.VER2_EDU` is built from it, so `JOINT_LIMITS_BY_ID` (deploy,
  motor tests), `limits.joint_limit_for` and `action_normalization` all use Ver.2 edu. Values are identical to
  0.6.0's `ver2_edu` profile (limits, default pose, normalisation, foot-roll clip), so Ver.2 manifests exported
  under 0.6.0 still validate.
- Removed: `models.VER1`, the `ver1` entry of `ROBOT_MODELS`, manifest schema 2 (`SUPPORTED_SCHEMAS = (3,)`).
  Every function's `model` default is `"ver2_edu"`.
- Ver.2 edu hip roll: the far fence (−120°) sets the action scale, so the near fence (+10°) sits 1.1 sigma from the
  default; the fence test states that exception.

<br>

## 0.6.0 — 2026-09-27

Recorded with 1.0.0 (the tag was cut without an entry).

- `models.py`: `RobotModel` / `FootRollClip` profiles `ver1` and `ver2_edu`; `robot_model(name)`.
- `foot_roll.py`: coupled foot-roll clip (12°, quadratic crank model) in numpy, parity with the training term.
- Manifest schema 3: `robot_model`, `foot_roll_limit`, `foot_roll_coeffs`, `foot_roll_pairs`; `ActionPipeline`
  applies the roll clip in float64.
- `limits` functions take `model=` (default `ver1`).

<br>

## 0.5.0 — 2026-09-14

Recorded after the fact on 2026-09-24: the tag was cut by hand, not with `setup/release.sh`,
so this entry and the pin updates were missing.

**Control gains are per joint.** `JOINT_CONTROL_GAINS` gives kp/kd per joint role and
`CONTROL_GAINS_BY_JOINT` maps it onto every actuated joint. `ACTUATOR_PARAMETERS`
`stiffness` / `damping` are now per-joint dicts instead of one scalar per motor model.
`MOTOR_CONTROL_KP` / `MOTOR_CONTROL_KD` (40 / 2) remain for tools that command a uniform gain.

| Joint role | kp | kd |
| --- | ---: | ---: |
| hip yaw, hip pitch, hip roll | 100 | 2 |
| knee pitch | 150 | 4 |
| ankle upper, ankle lower | 40 | 2 |

**Motor physics.**

- `MOTOR_PHYSICS` splits friction into `frictionloss`, `static_friction` and `viscous_friction`,
  all `0.0` (0.4.0: `frictionloss` 0.1 on RS02, 0.2 on RS03).
- `ACTUATOR_PARAMETERS` adds `dynamic_friction`, `viscous_friction`, `effort_limit_sim`
  (`PEAK_TORQUE`) and `velocity_limit_sim` (`VELOCITY_LIMIT`).
- New `NO_LOAD_SPEED` (RS02 42.9, RS03 20.9 rad/s), `VELOCITY_LIMIT_DERATE = 0.9` and
  `VELOCITY_LIMIT` (38.61 / 18.81 rad/s).
- `RATED_TORQUE["rs03"]` is the standstill continuous value, `13.0` (0.4.0: `20.0`, the
  heatsinked rotating rating).

**Action scales are derived, not tabulated.** `ACTION_SCALE_RAD` is computed per joint as
`max(near / 3, far / RUNNER_ACTION_CLIP)`, capped at `MAX_ACTION_SCALE_RAD = 0.25`, so the near
fence sits at least 3 sigma out and the far fence stays reachable inside the runner clip.
`action_normalization` now rejects a scale that cannot reach its far clip, instead of one that
creates a near dead zone.

| Joint pair | 0.4.0 | 0.5.0 |
| --- | ---: | ---: |
| hip yaw | 0.117718 | 0.25 |
| hip pitch | 0.116809 | 0.25 |
| hip roll | 0.031698 | 0.152626 |
| knee pitch | 0.078943 | 0.25 |
| ankle upper | 0.025735 | 0.1201 |
| ankle lower | 0.028228 | 0.131736 |

**Observation contract with history.** One frame is `OBSERVATION_TERM_SIZES` =
`joint_pos_rel 12, joint_vel_rel 12, imu_ang_vel 3, projected_gravity 3, velocity_commands 3,
gait_phase 2, last_action 12` (47); `OBSERVATION_HISTORY_LENGTH = 5` gives `OBSERVATION_SIZE = 235`,
term-major and oldest frame first. New `assemble_observation_frame`, `ObservationHistory`,
`GAIT_PERIOD_S = 0.8` and `gait_phase_at`. `assemble_observation` takes the new terms, so
0.4.0 callers must be updated.

Checkpoints and manifests built on 0.4.0 are incompatible with these scales, gains and
observations and must not be deployed.

<br>

## 0.4.0 — 2026-09-10

`ACTION_SCALE_RAD` is rescaled per joint so the nearest target clip is reached at
approximately `|a| = RUNNER_ACTION_CLIP = 14`. Under 0.3.0 the nearest clip was reached
as early as `|a| = 1.78` on `hip_roll`; the rest of the runner range produced the same
clipped target and gave the policy no motion response or useful gradient. The new scales
remove that target-clip dead zone and reduce target sensitivity, especially on hip roll,
knee, and ankle.

| Joint pair | 0.3.0 | 0.4.0 |
| --- | ---: | ---: |
| hip yaw | 0.12 | 0.117718 |
| hip pitch | 0.25 | 0.116809 |
| hip roll | 0.25 | 0.031698 |
| knee pitch | 0.25 | 0.078943 |
| ankle upper | 0.15 | 0.025735 |
| ankle lower | 0.15 | 0.028228 |

The farther side of an asymmetric joint range is intentionally no longer reachable.
The standing-pose offset, target clips, `RUNNER_ACTION_CLIP`, observation layout, gains,
and joint limits are unchanged. Existing checkpoints and policy manifests are incompatible
with this action mapping and must not be resumed or deployed.

<br>

## 0.3.0 — 2026-09-08

`action_normalization()` no longer normalizes against the joint range. It now maps
the policy action relative to the standing pose with a fixed per-joint step size,
the convention used by every published humanoid sim-to-real stack (Unitree G1's
`unitree_rl_gym` is `target = default_joint_angles + 0.25 * action`).

| | 0.2.0 | 0.3.0 |
| --- | --- | --- |
| `offset` | `(clip_lo + clip_hi) / 2` | `DEFAULT_JOINT_POS[name]` |
| `scale` | `(clip_hi - clip_lo) / 2` | `ACTION_SCALE_RAD[name]` |
| `clip` | `(lo + margin, hi - margin)` | unchanged |
| `a = 0` commands | the midpoint of the joint range | the standing pose |
| `\|a\| = 1` spans | the whole joint range | 7-25 % of it |
| joint limit reached at | `\|a\| = 1` | `\|a\|` up to 13.73 |

Under 0.2.0 an asymmetric joint put its near mechanical limit at `a = 1` while the
standing pose sat at a non-zero action (hip_roll `a = 0.651`), so a policy with
`sigma = 0.3` crossed the clip on 13 % of steps and every action unit was a
different number of radians per joint (hip_roll 73.9 deg, hip_yaw 95.0 deg). Under
0.3.0 the standing pose is `a = 0` for every joint, one action unit is a fixed
small angle, and the nearest limit sits 1.78 action units away instead of 1.00.

`PolicyContract.validate()` now rejects a manifest whose `action_offsets`, `action_scales`
or `target_clips` disagree with the current `action_normalization()`. Before this, a manifest
written under an older mapping loaded without complaint and commanded different joint angles
on the real robot; `joint_order` was checked but the numbers that decide the actual target
were not. `runner_action_clip` is deliberately not checked — it is a training hyperparameter,
and a smaller clip is self-consistent rather than a wrong-target hazard.

Manifest schema 2 records SHA-256 fingerprints for the complete MuJoCo XML/mesh bundle,
the `robonex-common` Python source, and the training package/scripts in addition to the
policy file. Deployment verifies the model bundle and common source before simulation,
so an uncommitted source or generated-model change can no longer hide behind an unchanged
Git commit.

| Added | Contents |
| --- | --- |
| `joints.DEFAULT_JOINT_POS` | Mildly bent policy standing pose; hardware and URDF mechanical zero remain all zero |
| `limits.ACTION_SCALE_RAD` | Radians per action unit. hip_yaw 0.12, hip_pitch/roll/knee 0.25, ankle 0.15 |
| `limits.DEFAULT_ACTION_MARGIN_RAD` | 0.01, the former `action_normalization` default made explicit |
| `limits.RUNNER_ACTION_CLIP` | 14.0, the raw-action clip the RL runner applies |
| `limits.action_limit_reach()` | Action value at which each joint reaches its clip |
| `policy.ACTION_CONTRACT_TOLERANCE_RAD` | 1e-9, the manifest-vs-contract comparison tolerance |

`RUNNER_ACTION_CLIP` replaces the 3.0 that `robonex-balancing` and `robonex-walking`
each hardcoded. With the 0.3.0 scales a raw action of 3.0 would leave 9 of 12 joints
unable to reach their mechanical limit at all, so the clip has to be the largest
`action_limit_reach()` magnitude (13.73, at hip_yaw) rounded up. A test enforces this.

`action_normalization()` now raises if the standing pose falls outside the clipped
range or if a scale is non-positive.

Every policy trained against 0.2.0 or earlier maps actions to different targets and
must be retrained. Checkpoints, exported ONNX and manifests from before this release
are not portable.

## 0.2.0 — 2026-09-07

Joint limits in `ACTUATED_JOINTS` replaced with the full measured reachable range.
The previous values were the conservative minimum needed for walking; these are the
mechanical travel measured on the assembled robot (`joint_limit_20260907T202634.csv`),
matched left/right to the smaller magnitude of each mirrored pair and rounded inward.

| Joint | 0.1.0 (deg) | 0.2.0 (deg) |
| --- | --- | --- |
| `l/r_hip_yaw` | −40 / +40 | −95 / +95 |
| `l/r_hip_pitch` | −50 / +50 | −100 / +100 |
| `l_hip_roll` | −60 / +5 | −123 / +26 |
| `r_hip_roll` | −5 / +60 | −26 / +123 |
| `l_knee_pitch` | −50 / +5 | −86 / +54 |
| `r_knee_pitch` | −5 / +50 | −54 / +86 |
| `l_ankle_upper`, `l_ankle_lower` | −35 / +25, −25 / +35 | −35 / +33 |
| `r_ankle_upper`, `r_ankle_lower` | −25 / +35, −35 / +25 | −33 / +35 |

Every right joint is now the exact sign mirror of its left counterpart
(`r.lower, r.upper == -l.upper, -l.lower`), verified in MuJoCo: only that pairing
produces `roll_L == -roll_R` and `pitch_L == pitch_R` at a mirrored ankle pose.
The old `ID11 == ID6 / ID12 == ID5` crossed-identical description happened to agree
with the mirror only because the previous left ankle ranges were antisymmetric
within the leg; it no longer holds and its test was replaced.

`action_normalization()` derives `offset`/`scale`/`clip` from this table, so every
policy trained against 0.1.0 maps actions to different targets under 0.2.0 and must
be retrained. Checkpoints and exported ONNX from before this release are not portable.

Tests now cross-check the table against `robonex-description`'s `urdf/robonex.urdf`
so the two cannot drift apart again.

## 0.1.0 — 2026-09-03

First tagged release.

| Added | Contents |
| --- | --- |
| `paths` | `resolve_repo`, `repo_file`, `description_model`, `git_commit` |
| `imu` | `MOUNT_ROLL_DEG`, `DEFAULT_IMU_PORT`, `DEFAULT_IMU_BAUDRATE`, `EXPECTED_UPRIGHT_GRAVITY` |
| `actuators` | `ACTUATOR_PARAMETERS` |
| `runtime` | `ActionPipeline`, `assemble_observation` — needs the `policy` extra |
| `joints` | `channel_for_motor_id` |
| `protocol` | `FAULT_BIT_NAMES`, `decode_fault_bits` |
| Packaging | `__version__`, `py.typed` |

| Removed | Reason |
| --- | --- |
| `protocol.build_arb`, `protocol.parse_arb` | No callers |
| `Motor.write_param_u16`, `Motor.write_param_f32` | No callers |

`__init__` re-exports every stdlib-only module. `runtime` is excluded so `import robonex_common` never requires numpy.
