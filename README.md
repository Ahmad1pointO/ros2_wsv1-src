# ROS 2 Robotic Arms — Simulation & Trajectory Control

A ROS 2 Humble workspace for learning robot modelling, simulation and control. It contains URDF/Xacro robot descriptions, Gazebo simulation launch files and `ros2_control` configurations for two robotic arms, both driven by the **Joint Trajectory Controller** (spline-interpolated motion from position / velocity / acceleration waypoints).

| Package | Description |
|---|---|
| [`my_robot_description`](my_robot_description/) | 2-DOF planar robotic arm — Gazebo + RViz, `arm_trajectory_controller` |
| [`scara_robot_description`](scara_robot_description/) | 4-DOF ABB-style SCARA robot (RRPR) — Gazebo + RViz, `scara_trajectory_controller` |
| [`scara_control`](scara_control/) | Python action clients for the SCARA: an automated pick cycle from predefined joint angles, and Cartesian control using inverse kinematics |
| [`my_robot_interfaces`](my_robot_interfaces/) | Custom messages, services and actions |
| [`my_project`](my_project/) | Python nodes used while learning ROS 2 basics |

---

## Robots

<table>
  <tr>
    <th>ABB SCARA Robot (4-DOF)</th>
    <th>2-DOF Robotic Arm</th>
  </tr>
  <tr>
    <td><img src="videos/Abb_scara_robot.png" alt="ABB SCARA robot in Gazebo" width="400"></td>
    <td><img src="videos/2DOF_arm.png" alt="2-DOF robotic arm" width="400"></td>
  </tr>
  <tr>
    <th colspan="2">ABB SCARA in Action — Automated Pick Cycle (Gazebo + RViz)</th>
  </tr>
  <tr>
    <td colspan="2" align="center"><img src="videos/ABB_Scara_in_action_with_predefined_path.png" alt="ABB SCARA running the predefined pick cycle in Gazebo and RViz" width="800"></td>
  </tr>
</table>

---

## Demonstrations

### ABB SCARA in Action — Automated Pick Cycle (Predefined Path)

The `pick_and_place` node from `scara_control` sends one 3-waypoint trajectory to the controller, shown here in Gazebo and RViz.

<img src="videos/ABB_Scara_in_action_with_predefined_path.png" alt="ABB SCARA running the predefined pick cycle in Gazebo and RViz" width="720">

<video src="videos/ABB_Scara_in_action_with_predefined_path.webm" controls width="720"></video>

▶️ [Watch the ABB SCARA automated pick cycle](videos/ABB_Scara_in_action_with_predefined_path.webm)

if the video does not open, click "view raw".

### ABB SCARA Robot (4-DOF)

<video src="videos/Abb_Scara_robot.webm" controls width="720"></video>

▶️ [Watch the ABB SCARA robot demo](videos/Abb_Scara_robot.webm)

if the video does not open, click "view raw".

### 2-DOF Robotic Arm — Joint Trajectory Controller

<video src="videos/Robotic-arm-trajeectory-controleller.webm" controls width="720"></video>

▶️ [Watch the 2-DOF robotic arm demo](videos/Robotic-arm-trajeectory-controleller.webm)

if the video does not open, click "view raw".

---

## Prerequisites

- Ubuntu 22.04
- [ROS 2 Humble](https://docs.ros.org/en/humble/Installation.html) (desktop install)
- Gazebo Classic 11

## Installation

### 1. Install dependencies

```bash
sudo apt update
sudo apt install -y \
  python3-colcon-common-extensions \
  ros-humble-xacro \
  ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-rviz2 \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-gazebo-ros2-control
```

### 2. Clone the repository into a workspace

```bash
mkdir -p ~/ros2_wsv1
cd ~/ros2_wsv1
git clone https://github.com/Ahmad1pointO/ros2_wsv1-src.git src
```

### 3. Build the workspace

```bash
cd ~/ros2_wsv1
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
```

> **Tip:** add `source ~/ros2_wsv1/install/setup.bash` to your `~/.bashrc` so every new terminal is ready to use.

---

## Usage

Each command below needs a sourced terminal (`source ~/ros2_wsv1/install/setup.bash`).

# 2-DOF Robotic Arm (`my_robot_description`)

**Terminal 1 — launch the simulation:**

```bash
ros2 launch my_robot_description arm_display.launch.py
```

**Terminal 2 — send a trajectory goal:**

```bash
ros2 action send_goal /arm_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{
  trajectory: {
    joint_names: ['base_to_link_1_joint', 'link_1_to_link_2_joint'],
    points: [
      { positions: [1.0, -0.5], velocities: [0.0, 0.0], time_from_start: { sec: 3, nanosec: 0 } },
      { positions: [0.0, 0.0],  velocities: [0.0, 0.0], time_from_start: { sec: 6, nanosec: 0 } }
    ]
  }
}" --feedback
```

📄 Full command reference, including the position + velocity + acceleration variant: [`my_robot_description/Commands-used.md`](my_robot_description/Commands-used.md)

# ABB SCARA Robot (`scara_robot_description`)

**Terminal 1 — launch the simulation:**

```bash
ros2 launch scara_robot_description scara_gazebo.launch.py
```

**Terminal 2 — send a pick-style trajectory goal:**

```bash
ros2 action send_goal /scara_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{
  trajectory: {
    joint_names: ['joint_1', 'joint_2', 'joint_3', 'joint_4'],
    points: [
      { positions: [0.8, -1.2, 0.0, 1.57],   velocities: [0.0, 0.0, 0.0, 0.0], accelerations: [0.0, 0.0, 0.0, 0.0], time_from_start: { sec: 3, nanosec: 0 } },
      { positions: [0.8, -1.2, -0.12, 1.57], velocities: [0.0, 0.0, 0.0, 0.0], accelerations: [0.0, 0.0, 0.0, 0.0], time_from_start: { sec: 5, nanosec: 0 } },
      { positions: [0.0, 0.0, 0.0, 0.0],     velocities: [0.0, 0.0, 0.0, 0.0], accelerations: [0.0, 0.0, 0.0, 0.0], time_from_start: { sec: 8, nanosec: 0 } }
    ]
  }
}" --feedback
```

📄 Full command reference, including how the package was created: [`scara_robot_description/Commands _used_in_scara_pkg.md`](scara_robot_description/Commands%20_used_in_scara_pkg.md)

# Automated Pick Cycle (`scara_control`)

Instead of typing the action goal by hand, the `pick_and_place` node sends the whole cycle from Python.

<img src="videos/ABB_Scara_in_action_with_predefined_path.png" alt="ABB SCARA running the predefined pick cycle in Gazebo and RViz" width="720">

**Terminal 1 — build and launch the simulation (Gazebo + RViz):**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 launch scara_robot_description scara_gazebo.launch.py
```

**Terminal 2 — build and run the pick cycle:**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 run scara_control pick_and_place
```

The node waits for `/scara_trajectory_controller/follow_joint_trajectory`, then sends one goal with three waypoints:

| Waypoint | Time | Joint positions `[j1, j2, j3, j4]` | Motion |
|---|---|---|---|
| 1 | 3 s | `[0.8, -1.2, 0.0, 1.57]` | Swing over the pick station |
| 2 | 5 s | `[0.8, -1.2, -0.12, 1.57]` | Lower the quill 12 cm to the part |
| 3 | 8 s | `[0.0, 0.0, 0.0, 0.0]` | Retract and return home |

While the arm moves, it logs the live position error of all four joints. When the trajectory finishes, it reports whether the cycle succeeded, then exits.

> **Current limitations:** this node uses predefined joint angles (for Cartesian targets, see the inverse kinematics section below), each run performs one cycle (no loop yet), and there is no place station or gripper.

📄 Package creation command: [`scara_control/Commands_used_in_control_package.md`](scara_control/Commands_used_in_control_package.md)

# Inverse Kinematics (IK) Implementation on the Arm

The `interactive_scara` node moves the SCARA to a tool position and yaw that you type, instead of predefined joint angles. It solves the closed-form inverse kinematics for `(x, y, z, yaw)`, then sends the resulting joint angles to `scara_trajectory_controller` as a 3-second move.

**Terminal 1 — build and launch the simulation (Gazebo + RViz):**

```bash
cd ~/ros2_wsv1
colcon build
source install/setup.bash
ros2 launch scara_robot_description scara_gazebo.launch.py
```

**Terminal 2 — start the interactive controller:**

```bash
cd ~/ros2_wsv1
source install/setup.bash
ros2 run scara_control interactive_cartesian_scara
```

At the prompt, enter `X Y Z YAW` separated by spaces (metres and radians), or `q` to quit. These are the test values used:

| Input | Solved `[j1, j2, j3, j4]` | What happens |
|---|---|---|
| `0.40 0.25 0.245 0.0` | `[1.247, -1.5232, 0.0, 0.2762]` | Swings to a front-left hover |
| `0.40 0.25 0.125 0.0` | `[1.247, -1.5232, -0.12, 0.2762]` | Lowers the quill 12 cm |
| `0.35 -0.30 0.180 1.57` | `[0.0, -1.5708, -0.065, 3.1408]` | Swings to the front-right at mid-height and turns the tool to 90° |
| `1.50 0.00 0.200 0.0` | none | Rejected as out of reach, so the robot does not move |

▶️ [Watch the inverse kinematics simulation](videos/Scara_robot_simulation_with_Ik_DEC_8.webm). If the video does not open, click "view raw".

📄 More detail: [`scara_control/README.md`](scara_control/README.md#cartesian-control-with-inverse-kinematics) · Derivation: [`Scara_inverse_kinematics.md`](scara_control/scara_control/Scara_inverse_kinematics.md)

---

## How trajectory interpolation works

The `JointTrajectoryController` builds a spline between waypoints based on the fields you provide:

| Fields given per waypoint | Spline used |
|---|---|
| positions only | Linear |
| positions + velocities | Cubic (3rd-degree polynomial) |
| positions + velocities + accelerations | Quintic (5th-degree polynomial) |

Quintic splines give smooth position, velocity and acceleration profiles, which is why the SCARA example specifies all three.

---

## Repository Structure

```
src/
├── my_robot_description/       # 2-DOF arm: urdf/, config/, launch/
├── scara_robot_description/    # SCARA robot: urdf/, config/, launch/
├── scara_control/              # SCARA action clients and inverse kinematics solver
├── my_robot_interfaces/        # Custom msg / srv / action definitions
├── my_project/                 # Python learning nodes
└── videos/                     # Demo recordings and screenshots
```

## License

Released under the [MIT License](LICENSE).
