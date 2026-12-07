# scara_control

A ROS 2 Humble Python package that commands the 4-DOF ABB-style SCARA robot from [`scara_robot_description`](../scara_robot_description/).

Its nodes are action clients for the robot's Joint Trajectory Controller, so you don't have to type a long `ros2 action send_goal` command by hand. `pick_and_place` performs a pick cycle from predefined joint angles, and [`interactive_scara`](#cartesian-control-with-inverse-kinematics) moves the tool to coordinates you type.

![ABB SCARA running the predefined pick cycle in Gazebo and RViz](../videos/ABB_Scara_in_action_with_predefined_path.png)

▶️ [Watch the demo video](../videos/ABB_Scara_in_action_with_predefined_path.webm). If it does not open, click "view raw".

---

## How it works with `scara_robot_description`

This package does not start the robot. It needs the simulation from `scara_robot_description` to be running first.

| Package | Role |
|---|---|
| `scara_robot_description` | Robot model (URDF/Xacro), Gazebo + RViz launch, and `ros2_control` controllers. It provides the action server `/scara_trajectory_controller/follow_joint_trajectory`. |
| `scara_control` | The `pick_and_place` node. It connects to that action server and sends the trajectory goal. |

```
pick_and_place (action client)
        │  FollowJointTrajectory goal
        ▼
/scara_trajectory_controller (JointTrajectoryController)
        │  position commands, 100 Hz
        ▼
gazebo_ros2_control ──► SCARA robot in Gazebo
```

---

## Dependencies

- `rclpy`
- `control_msgs`
- `trajectory_msgs`
- `builtin_interfaces`

You also need the `scara_robot_description` package in the same workspace. See the [main README](../README.md#installation) for the full install steps.

---

## How to run

Both packages need to be in `~/ros2_wsv1/src`.

**Terminal 1: build and launch the SCARA simulation (Gazebo + RViz)**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 launch scara_robot_description scara_gazebo.launch.py
```

Wait until Gazebo shows the robot and the terminal shows that both `joint_state_broadcaster` and `scara_trajectory_controller` are active.

**Terminal 2: run the pick cycle**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 run scara_control pick_and_place
```

To build only this package, run `colcon build --packages-select scara_control`.

---

## Cartesian control with inverse kinematics

The `interactive_scara` node lets you type a tool position and yaw instead of joint angles. It solves the inverse kinematics (IK), then sends the result to the same trajectory controller as a 3-second move.

| File | Purpose |
|---|---|
| [`scara_ik_solver.py`](scara_control/scara_ik_solver.py) | Closed-form IK: `(x, y, z, yaw)` to `[j1, j2, j3, j4]` |
| [`interactive_cartesian_scara.py`](scara_control/interactive_cartesian_scara.py) | Terminal prompt that moves the robot to each target |
| [`Scara_inverse_kinematics.md`](scara_control/Scara_inverse_kinematics.md) | Full derivation of the equations |

In short, the elbow angle comes from the law of cosines, the shoulder angle from `atan2`, the quill from `z - 0.245`, and the wrist from `yaw - j1 - j2`. The interactive node always uses the solution with a negative elbow angle (`elbow_up=True`).

### Run it

**Terminal 1: build and launch the SCARA simulation (Gazebo + RViz)**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 launch scara_robot_description scara_gazebo.launch.py
```

Wait until Gazebo shows the robot and the terminal shows that both `joint_state_broadcaster` and `scara_trajectory_controller` are active.

**Terminal 2: start the interactive controller**

```bash
cd ~/ros2_wsv1
source install/setup.bash
ros2 run scara_control interactive_cartesian_scara
```

At the prompt, enter four numbers separated by spaces, `X Y Z YAW`. Enter `q` to quit.

| Input | Meaning | Range |
|---|---|---|
| `X`, `Y` | Tool position in metres | `sqrt(X² + Y²)` from 0.05 to 0.65 |
| `Z` | Tool tip height in metres | 0.095 to 0.245 |
| `YAW` | Tool orientation in radians | for example `0.0` or `1.57` |

A point inside the radius range can still be rejected if it needs a joint to go past its limit.

### Test coordinates

Enter these one at a time:

| Input | Solved `[j1, j2, j3, j4]` | What happens |
|---|---|---|
| `0.40 0.25 0.245 0.0` | `[1.247, -1.5232, 0.0, 0.2762]` | Swings to a front-left hover |
| `0.40 0.25 0.125 0.0` | `[1.247, -1.5232, -0.12, 0.2762]` | Lowers the quill 12 cm |
| `0.35 -0.30 0.180 1.57` | `[0.0, -1.5708, -0.065, 3.1408]` | Swings to the front-right at mid-height and turns the tool to 90° |
| `1.50 0.00 0.200 0.0` | none | Rejected: radius 1.50 m is out of reach, so the robot does not move |

### Demo video

▶️ [Watch the inverse kinematics simulation](../videos/Scara_robot_simulation_with_Ik_DEC_8.webm). If it does not open, click "view raw".

---

## The pick cycle

The node sends one goal containing three waypoints. Each waypoint includes positions, velocities and accelerations, so the controller follows a smooth quintic spline between them.

| Waypoint | Time | Joint positions `[j1, j2, j3, j4]` | Motion |
|---|---|---|---|
| 1 | 3 s | `[0.8, -1.2, 0.0, 1.57]` | Swing over the pick station |
| 2 | 5 s | `[0.8, -1.2, -0.12, 1.57]` | Lower the quill 12 cm to the part |
| 3 | 8 s | `[0.0, 0.0, 0.0, 0.0]` | Retract and return home |

Units: `joint_1`, `joint_2` and `joint_4` are in radians, and `joint_3` (the prismatic quill) is in metres.

### Expected output

```
Waiting For the scara_trajectory_cntroller action server....
Sending 3-waypoint quintic pick-and-place trajectory...
Trajectory Goal Accepted by Controller!, Executing Trajectory spline...
Live Joint Position Errors[j1, j2, j3, j4]: [...]
Trajectory Execution Complete: SUCCESS, Pick and Place cycle complete!
```

After the result, the node shuts down. Run it again to repeat the cycle.

### Changing the motion

Edit the waypoints in `send_pick_and_place_goal()` in [`scara_control/pick_and_place_client.py`](scara_control/pick_and_place_client.py), then rebuild. Keep each joint inside its limits from the URDF:

| Joint | Type | Limits |
|---|---|---|
| `joint_1` | Revolute (shoulder) | −2.44 to 2.44 rad |
| `joint_2` | Revolute (elbow) | −2.61 to 2.61 rad |
| `joint_3` | Prismatic (quill) | −0.15 to 0.0 m |
| `joint_4` | Revolute (wrist roll) | −6.28 to 6.28 rad |

---

## Troubleshooting

| Problem | Likely cause |
|---|---|
| Node stays at "Waiting For the ... action server" | The simulation is not running, or the controllers have not loaded yet. Check with `ros2 control list_controllers`. |
| `Package 'scara_control' not found` | The terminal is not sourced. Run `source install/setup.bash` from `~/ros2_wsv1`. |
| "Trajectory Goal was Rejected by Controller!" | A joint name is misspelled, or a position is outside the joint limits. |

---

## Current limitations and next steps

- **Joint-space motion:** Cartesian targets are converted to joint angles, so the tool does not travel in a straight line between them.
- **One cycle per run:** the node does not loop yet.
- **No place step:** there is no place station or gripper yet.
