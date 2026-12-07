# import math
# # Exact physical dimensions from abb_scara.urdf.xacro
# L1 = 0.35       # Inner arm length (m)
# L2 = 0.30       # Outer arm length (m)
# Z_HOME = 0.245  # Tool flange tip height when joint_3 = 0.0 (m)


# def compute_scara_ik(x:float, y:float, z:float, yaw:float, elbow_up:bool=True) -> list:
#     """
#     Closed-form Analytical Inverse Kinematics for the 4-DOF ABB SCARA (RRPR).

#     Args:
#         x (float): Target X position in meters (world frame)
#         y (float): Target Y position in meters (world frame)
#         z (float): Target tool-tip Z height in meters (world frame)
#         yaw (float): Desired global tool orientation around Z in radians
#         elbow_up (bool): True for elbow-left/up (theta_2 < 0), False for elbow-right/down (theta_2 > 0)

#     Returns:
#         list[float]: [theta_1 (rad), theta_2 (rad), d_3 (m), theta_4 (rad)]
#     """

#     #1. Planner X-Y Reacheabitlity check: Compute the distance from the base to the target point and check if it's within the SCARA's reach
#     r_sq = x**2 +y**2
#     r = math.sqrt(r_sq)
#     r_min = abs(L1 - L2)
#     r_max = L1 + L2
#     if r < r_min or r > r_max:
#         raise ValueError(
#             f"Target ({x:.3f}, {y:.3f}) has radius r={r:.3f}m, outside SCARA reach [{r_min:.2f}m, {r_max:.2f}m]."
#             )


#     #2. Solvve the Joint 2 (Elbow Angle theta_2) Via Law of Cosines
#     D = (r_sq - L1**2 - L2**2) / (2.0 * L1 * L2)
#     #Clamp D to [-1.0, 1.0] to prevent the floating point doain eror near the workspace
#     D = max(-1.0, min(1.0, D))

#     sin_theta_2 = math.sqrt(1.0 - D**2)
#     if elbow_up:
#         sin_theta_2 = -sin_theta_2

#     theta_2 = math.atan2(sin_theta_2, D)

#     #3. Solve for Joint 1 (Shoulder/Base Angle theta_1)
#     k1 = L1 + L2 * math.cos(theta_2)
#     k2 = L2 * math.sin(theta_2)
#     theta_1 = math.atan2(x,y) - math.atan2(k2,k1)

#     #4. Solve for Joint 3 (Prismatic Z Extension d_3 in parameters)
#     d_3 = z - Z_HOME

#     #5. Solve for the Joint 4 (Wrist Roll Theta _4) and Normalize to [-pi, pi]
#     theta_4_raw = yaw - theta_1 - theta_2
#     theta_4 = math.atan2(math.sin(theta_4_raw), math.cos(theta_4_raw))

#     #6. Validate Againest exact URDF joint limits
#     if not (-2.44 <= theta_1 <= 2.44):
#         raise ValueError(f"theta_1={theta_1:.3f} rad outside joint limits [-2.44, 2.44] rad.")
#     if not (-2.61 <= theta_2 <= 2.61):
#         raise ValueError(f"theta_2={theta_2:.3f} rad outside joint limits [-2.61, 2.61] rad.")
#     if not (-0.15 <= d_3 <= 0.0):
#         raise ValueError(f"d_3={d_3:.3f} m outside joint limits [-0.15, 0.0] m.")
#     if not (-6.28 <= theta_4 <= 6.28):
#         raise ValueError(f"theta_4={theta_4:.3f} rad outside joint limits [-6.28, 6.28] rad.")

#     return [theta_1, theta_2, d_3, theta_4]



"""
V2.0
"""
import math


def compute_scara_ik(x: float, y: float, z: float, yaw: float, elbow_up: bool = True) -> list:
    """
    Closed-form Analytical Inverse Kinematics for the 4-DOF ABB SCARA (RRPR).

    Args:
        x (float): Target X position in meters (world frame)
        y (float): Target Y position in meters (world frame)
        z (float): Target tool-tip Z height in meters (world frame)
        yaw (float): Desired global tool orientation around Z in radians
        elbow_up (bool): True for elbow-left/up (theta_2 < 0), False for elbow-right/down (theta_2 > 0)

    Returns:
        list[float]: [theta_1 (rad), theta_2 (rad), d_3 (m), theta_4 (rad)]
    """
    # Exact physical dimensions from abb_scara.urdf.xacro
    L1 = 0.35       # Inner arm length (m)
    L2 = 0.30       # Outer arm length (m)
    Z_HOME = 0.245  # Tool flange tip height when joint_3 = 0.0 (m)

    # 1. Planar X-Y Reachability Check
    r_sq = x**2 + y**2
    r = math.sqrt(r_sq)
    r_min = abs(L1 - L2)  # 0.05 m
    r_max = L1 + L2       # 0.65 m
    eps = 1e-6
    if r < (r_min - eps) or r > (r_max + eps):
        raise ValueError(
            f"Target ({x:.3f}, {y:.3f}) has radius r={r:.3f}m, outside SCARA reach [{r_min:.2f}m, {r_max:.2f}m]."
        )

    # 2. Solve Joint 2 (Elbow Angle theta_2) via Law of Cosines
    D = (r_sq - L1**2 - L2**2) / (2.0 * L1 * L2)
    # Clamp D to [-1.0, 1.0] to prevent floating-point domain errors near workspace boundary
    D = max(-1.0, min(1.0, D))

    sin_theta_2 = math.sqrt(1.0 - D**2)
    if elbow_up:
        sin_theta_2 = -sin_theta_2

    theta_2 = math.atan2(sin_theta_2, D)

    # 3. Solve Joint 1 (Shoulder Angle theta_1)
    k1 = L1 + L2 * math.cos(theta_2)
    k2 = L2 * math.sin(theta_2)
    theta_1 = math.atan2(y, x) - math.atan2(k2, k1)

    # 4. Solve Joint 3 (Prismatic Z-Stroke d_3 in meters)
    d_3 = z - Z_HOME

    # 5. Solve Joint 4 (Wrist Roll theta_4) and normalize to [-pi, pi]
    theta_4_raw = yaw - theta_1 - theta_2
    theta_4 = math.atan2(math.sin(theta_4_raw), math.cos(theta_4_raw))

    # 6. Validate against exact URDF joint limits
    if not (-2.44 <= theta_1 <= 2.44):
        raise ValueError(f"joint_1 ({theta_1:.3f} rad) exceeds URDF limits [-2.44, 2.44].")
    if not (-2.61 <= theta_2 <= 2.61):
        raise ValueError(f"joint_2 ({theta_2:.3f} rad) exceeds URDF limits [-2.61, 2.61].")
    if not (-0.15 <= d_3 <= 0.0):
        raise ValueError(f"joint_3 ({d_3:.3f} m) exceeds URDF stroke limits [-0.15, 0.0].")
    if not (-6.28 <= theta_4 <= 6.28):
        raise ValueError(f"joint_4 ({theta_4:.3f} rad) exceeds URDF limits [-6.28, 6.28].")

    return [theta_1, theta_2, d_3, theta_4]
