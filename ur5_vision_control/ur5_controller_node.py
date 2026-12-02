#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class UR5ControllerNode(Node):
    def __init__(self):
        super().__init__('ur5_controller_node')

        self.declare_parameter('window_height', 512)

        self.joint_names = [
            'shoulder_pan_joint',
            'shoulder_lift_joint',
            'elbow_joint',
            'wrist_1_joint',
            'wrist_2_joint',
            'wrist_3_joint'
        ]
        self.current_joints = None
        self.last_direction = 0.0

        self.joint_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10
        )
        self.point_sub = self.create_subscription(
            Point, '/point', self.point_callback, 10
        )
        self.publisher_ = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )

        self.get_logger().info('UR5 controller node started (kliknij gore lub dol okna)')

    def joint_state_callback(self, msg):
        name_to_pos = dict(zip(msg.name, msg.position))
        if all(name in name_to_pos for name in self.joint_names):
            self.current_joints = [name_to_pos[name] for name in self.joint_names]

    def point_callback(self, msg):
        if self.current_joints is None:
            self.get_logger().warn('Czekam na /joint_states...')
            return

        window_height = self.get_parameter('window_height').value
        middle_y = window_height / 2.0
        direction = 1.0 if msg.y < middle_y else -1.0

        if direction == self.last_direction:
            return
        self.last_direction = direction

        target_pan = 1.8 if direction > 0 else -1.8

        # Stala predkosc katowa 0.6 rad/s w obie strony
        speed = 0.6
        distance = abs(target_pan - self.current_joints[0])
        total_time = max(0.5, distance / speed)
        sec = int(total_time)
        nanosec = int((total_time - sec) * 1e9)

        self.get_logger().info(f'Plynie do pan={target_pan:.2f} rad w {total_time:.2f} s')

        traj = JointTrajectory()
        traj.joint_names = self.joint_names

        point = JointTrajectoryPoint()
        point.positions = [
            target_pan,
            self.current_joints[1],
            self.current_joints[2],
            self.current_joints[3],
            self.current_joints[4],
            self.current_joints[5]
        ]
        point.time_from_start = Duration(sec=sec, nanosec=nanosec)

        traj.points = [point]
        self.publisher_.publish(traj)


def main(args=None):
    rclpy.init(args=args)
    node = UR5ControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
