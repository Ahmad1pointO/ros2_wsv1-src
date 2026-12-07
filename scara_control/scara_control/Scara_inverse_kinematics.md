# Analytical Inverse Kinematics for a 4-DOF RRPR SCARA Manipulator

## 1. Overview

This document derives the closed-form inverse kinematics (IK) for the ABB-style SCARA robot defined in `abb_scara.urdf.xacro`. The goal is to map a Cartesian target pose $(x, y, z, \phi)$ in the world frame to the joint vector $[\theta_1, \theta_2, d_3, \theta_4]$.

The derivation is purely geometric. It makes every trigonometric step, sign convention, and singularity condition explicit, so the implementation in the `scara_control` package can be written and verified against it.

## 2. Problem Decomposition

The RRPR architecture decouples into three independent sub-problems:

| Sub-problem | Controlled by | Description |
|---|---|---|
| Planar position $(x, y)$ | `joint_1` ($\theta_1$), `joint_2` ($\theta_2$) | Two-link planar arm |
| Vertical position $z$ | `joint_3` ($d_3$) | Prismatic quill stroke |
| Tool yaw $\phi$ | `joint_1`, `joint_2`, `joint_4` | $\phi = \theta_1 + \theta_2 + \theta_4$ |

## 3. Robot Parameters

All values are taken from the URDF.

**Arm lengths**

| Symbol | Value | URDF parameter |
|---|---|---|
| $L_1$ (inner arm) | 0.35 m | `link1_length` |
| $L_2$ (outer arm) | 0.30 m | `link2_length` |

**Vertical stack-up (with `joint_3` = 0)**

| Element | Dimension | Resulting height |
|---|---|---|
| `base_height` | 0.30 m | Base top at 0.30 m |
| `link1_height` | 0.08 m | Link 1 origin at 0.30 + 0.04 = 0.34 m |
| `link2_height` | 0.07 m | Link 2 origin at 0.34 + 0.04 + 0.035 = 0.415 m |
| `quill_length` | 0.30 m | Centered on link 2; quill bottom at 0.415 − 0.15 = 0.265 m |
| `flange_height` | 0.02 m | Tool flange tip at $Z_{home}$ = 0.245 m |

**Joint limits**

| Joint | Limit |
|---|---|
| `joint_1` | ±2.44 rad |
| `joint_2` | ±2.61 rad |
| `joint_3` | [−0.15, 0.0] m |
| `joint_4` | ±6.28 rad |

## 4. Derivation

Given a target tool-tip pose $(x, y, z, \phi)$ in the world frame:

### Step A: Elbow Angle $\theta_2$

In the top-down X-Y plane, the base origin, the elbow, and the target form a triangle with sides $L_1$, $L_2$, and $r = \sqrt{x^2 + y^2}$.

**1. Reachability check.** Before any trigonometry, verify that the target lies within the annular workspace:

$$|L_1 - L_2| \le \sqrt{x^2 + y^2} \le L_1 + L_2$$

For this robot, $0.05\ \text{m} \le r \le 0.65\ \text{m}$. Targets outside this range are unreachable.

**2. Law of cosines.**

$$x^2 + y^2 = L_1^2 + L_2^2 - 2 L_1 L_2 \cos(\pi - \theta_2)$$

Since $\cos(\pi - \theta_2) = -\cos\theta_2$:

$$\cos\theta_2 = \frac{x^2 + y^2 - L_1^2 - L_2^2}{2 L_1 L_2} = D$$

**3. Use `atan2` rather than `acos`.** Computing $\theta_2 = \arccos(D)$ directly is discouraged: it discards the sign of the angle and is numerically ill-conditioned near $D = \pm 1$. Instead, obtain $\sin\theta_2$ from the Pythagorean identity and use `atan2`:

$$\theta_2 = \operatorname{atan2}\left(\pm\sqrt{1 - D^2},\; D\right)$$

| Sign | Configuration |
|---|---|
| + | Elbow-right / elbow-down ($\theta_2 > 0$) |
| − | Elbow-left / elbow-up ($\theta_2 < 0$) |

In practice, clamp $D$ to $[-1, 1]$ after the reachability check to absorb floating-point error at the workspace boundary.

### Step B: Shoulder Angle $\theta_1$

With $\theta_2$ known, $\theta_1$ is the bearing of the target, $\operatorname{atan2}(y, x)$, minus the interior triangle angle at the shoulder:

$$\theta_1 = \operatorname{atan2}(y, x) - \operatorname{atan2}\big(L_2 \sin\theta_2,\; L_1 + L_2 \cos\theta_2\big)$$

This expression holds for both elbow configurations without quadrant ambiguity.

### Step C: Prismatic Joint $d_3$

At `joint_3` = 0, the tool-flange tip sits at $Z_{home} = 0.245$ m. The joint translates along +Z with limits $[-0.15, 0.0]$ m, so:

$$d_3 = z_{target} - Z_{home} = z_{target} - 0.245$$

*Example:* for a tool tip at $z = 0.145$ m, $d_3 = 0.145 - 0.245 = -0.10$ m, which lies within the joint stroke.

### Step D: Wrist Roll $\theta_4$

`joint_1`, `joint_2`, and `joint_4` all rotate about parallel vertical axes, so the tool yaw is the sum of the three joint angles:

$$\phi = \theta_1 + \theta_2 + \theta_4 \quad\Rightarrow\quad \theta_4 = \phi - \theta_1 - \theta_2$$

Wrap $\theta_4$ into $[-\pi, \pi]$ with `atan2(sin(theta_4), cos(theta_4))` to avoid unnecessary full rotations of the wrist.

## 5. Singularities

| Condition | Cause | Effect |
|---|---|---|
| $\theta_2 = 0$ ($r = L_1 + L_2$) | Arm fully extended | Boundary singularity; radial motion is lost |
| $\theta_2 = \pm\pi$ ($r = \lvert L_1 - L_2 \rvert$) | Arm fully folded | Inner boundary singularity |

Near these configurations $D \to \pm 1$ and small Cartesian changes demand large joint velocities. Trajectories should stay clear of the workspace boundary.

## 6. Implementation Plan

The IK will be implemented in the `scara_control` Python node.

**Method signature**

```python
compute_ik(self, x, y, z, yaw, elbow_up=True)
```

**Inputs**

- `x`, `y`, `z`: target position in meters.
- `yaw`: desired tool orientation in radians.
- `elbow_up`: selects between the two valid arm configurations.

**Built-in validation**

- Workspace reachability: $0.05 \le r \le 0.65$ m.
- Each solved joint is checked against the URDF `<limit>` bounds listed in Section 3.

**Return value**

- `[theta_1, theta_2, d_3, theta_4]` if a valid solution exists.
- `None`, with a clear logged error, if the target is unreachable or violates a joint limit.

**Usage**

Pick-and-place waypoints are specified as Cartesian $(x, y, z, \phi)$ tuples. Each is passed to `compute_ik()`, and the returned joint list is used directly to populate a `JointTrajectoryPoint`.
