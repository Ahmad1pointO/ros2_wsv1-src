import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration

from scara_control.scara_ik_solver import compute_scara_ik


class InteractiveCartesianScara(Node):

    def __init__(self):
        super().__init__('interactive_cartesian_scara')
        self._action_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/scara_trajectory_controller/follow_joint_trajectory'
        )
        self.get_logger().info('Waiting for scara_trajectory_controller action server...')
        self._action_client.wait_for_server()
        self.get_logger().info('Connected! Ready for interactive Cartesian commands.')

    def move_to_cartesian(self, x: float, y: float, z: float, yaw: float, duration_sec: int = 3):
        # 1. Solve Analytical Inverse Kinematics
        try:
            joint_targets = compute_scara_ik(x, y, z, yaw, elbow_up=True)
        except ValueError as err:
            self.get_logger().warn(f'Unreachable Target: {err}')
            return

        formatted_joints = [round(j, 4) for j in joint_targets]
        self.get_logger().info(f'IK Solved -> [J1, J2, J3, J4]: {formatted_joints}')

        # 2. Build Quintic Trajectory Goal
        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory.joint_names = ['joint_1', 'joint_2', 'joint_3', 'joint_4']

        point = JointTrajectoryPoint()
        point.positions = joint_targets
        point.velocities = [0.0, 0.0, 0.0, 0.0]
        point.accelerations = [0.0, 0.0, 0.0, 0.0]
        point.time_from_start = Duration(sec=duration_sec, nanosec=0)

        goal_msg.trajectory.points = [point]

        # 3. Send Goal & Wait Until Acceptance
        send_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Trajectory goal REJECTED by controller!')
            return

        # 4. Wait Until Motion Finishes
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        result = result_future.result().result

        if result.error_code == 0:
            self.get_logger().info(f'Reached ({x}, {y}, {z}, yaw={yaw}) successfully!\n')
        else:
            self.get_logger().warn(f'Motion ended with error code: {result.error_code}\n')

    def feedback_callback(self, feedback_msg):
        errors = [round(e, 4) for e in feedback_msg.feedback.error.positions]
        self.get_logger().info(f'Tracking Error: {errors}')


def main(args=None):
    rclpy.init(args=args)
    node = InteractiveCartesianScara()

    print("\n" + "="*60)
    print("  ABB SCARA INTERACTIVE CARTESIAN IK CONTROLLER")
    print("  Workspace Limits:")
    print("    Radius r = sqrt(x^2 + y^2) : 0.05m to 0.65m")
    print("    Height Z                   : 0.095m to 0.245m")
    print("    Yaw                        : in radians (e.g., 0.0, 1.57)")
    print("  Enter: X Y Z YAW   (or 'q' to quit)")
    print("="*60 + "\n")

    try:
        while rclpy.ok():
            user_str = input("Enter target [X Y Z YAW] > ").strip()
            if user_str.lower() in ['q', 'quit', 'exit']:
                print("Exiting interactive controller...")
                break

            parts = user_str.split()
            if len(parts) != 4:
                print("Invalid format! Please enter 4 numbers separated by spaces (e.g., 0.40 0.20 0.15 0.0)")
                continue

            try:
                x, y, z, yaw = map(float, parts)
            except ValueError:
                print("Invalid numbers! Please enter numeric values.")
                continue

            node.move_to_cartesian(x, y, z, yaw, duration_sec=3)

    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
