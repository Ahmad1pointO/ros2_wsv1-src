import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration

# Import our standalone IK math module
from scara_control.scara_ik_solver import compute_scara_ik


class CartesianScaraClient(Node):

    def __init__(self):
        super().__init__('cartesian_scara_client')
        self._action_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/scara_trajectory_controller/follow_joint_trajectory'
        )

    def build_waypoint(self, x: float, y: float, z: float, yaw: float, time_sec: int, elbow_up: bool = True) -> JointTrajectoryPoint:
        """Converts a Cartesian (x, y, z, yaw) pose into a quintic JointTrajectoryPoint."""
        joint_positions = compute_scara_ik(x, y, z, yaw, elbow_up=elbow_up)
        self.get_logger().info(
            f"Target ({x:.2f}, {y:.2f}, {z:.3f}, yaw={yaw:.2f}) -> Joints: {[round(j, 3) for j in joint_positions]}"
        )

        point = JointTrajectoryPoint()
        point.positions = joint_positions
        point.velocities = [0.0, 0.0, 0.0, 0.0]
        point.accelerations = [0.0, 0.0, 0.0, 0.0]
        point.time_from_start = Duration(sec=time_sec, nanosec=0)
        return point

    def send_cartesian_cycle(self):
        self.get_logger().info('Waiting for scara_trajectory_controller action server...')
        self._action_client.wait_for_server()

        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory.joint_names = ['joint_1', 'joint_2', 'joint_3', 'joint_4']

        try:
            # Define a real-world Cartesian Pick-and-Place sequence:
            waypoints = [
                # 1. Hover above Pick Station at (X=0.40m, Y=0.25m, Z=0.245m)
                self.build_waypoint(x=0.40, y=0.25, z=0.245, yaw=0.0, time_sec=3),
                # 2. Dip quill down 12cm to Z=0.125m to grasp object
                self.build_waypoint(x=0.40, y=0.25, z=0.125, yaw=0.0, time_sec=5),
                # 3. Lift object back to Z=0.245m
                self.build_waypoint(x=0.40, y=0.25, z=0.245, yaw=0.0, time_sec=7),
                # 4. Swing across to Place Station at (X=0.40m, Y=-0.25m) and rotate yaw 90 deg (1.57 rad)
                self.build_waypoint(x=0.40, y=-0.25, z=0.245, yaw=1.57, time_sec=10),
                # 5. Lower quill to Z=0.125m to release object
                self.build_waypoint(x=0.40, y=-0.25, z=0.125, yaw=1.57, time_sec=12),
                # 6. Retract and return to fully extended Home (X=0.65m, Y=0.0m, Z=0.245m)
                # self.build_waypoint(x=0.65, y=0.00, z=0.245, yaw=0.0, time_sec=15),

                # 6. (NEW) Retract and return to safe non-singular Home (X=0.55m, Y=0.0m, Z=0.245m)
                self.build_waypoint(x=0.55, y=0.00, z=0.245, yaw=0.0, time_sec=15),

            ]
        except ValueError as err:
            self.get_logger().error(f"IK Solver Error: {err}")
            return False
            # rclpy.shutdown()
            # return

        goal_msg.trajectory.points = waypoints
        self.get_logger().info('Sending 6-waypoint Cartesian Pick-and-Place trajectory...')

        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Trajectory goal was REJECTED by controller!')
            rclpy.shutdown()
            return

        self.get_logger().info('Cartesian trajectory ACCEPTED! Executing...')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        errors = [round(e, 4) for e in feedback_msg.feedback.error.positions]
        self.get_logger().info(f'Live Tracking Error [J1, J2, J3, J4]: {errors}')

    def get_result_callback(self, future):
        result = future.result().result
        if result.error_code == 0:
            self.get_logger().info('Cartesian Pick-and-Place SUCCEEDED!')
        else:
            self.get_logger().warn(f'Finished with error code: {result.error_code}')
        rclpy.shutdown()


# def main(args=None):
#     rclpy.init(args=args)
#     node = CartesianScaraClient()
#     node.send_cartesian_cycle()
#     rclpy.spin(node)
def main(args=None):
    rclpy.init(args=args)
    node = CartesianScaraClient()
    if node.send_cartesian_cycle():
        rclpy.spin(node)
    else:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
