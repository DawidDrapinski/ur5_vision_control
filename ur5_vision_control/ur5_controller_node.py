#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class UR5ControllerNode(Node):
    def __init__(self):
        super().__init__('ur5_controller_node')

        # Parametr wysokosci okna (domyslnie 512)
        self.declare_parameter('window_height', 512)

        # Subskrybent punktu klikniecia /point
        self.subscription = self.create_subscription(
            Point, '/point', self.point_callback, 10
        )

        # Publikator trajektorii dla kontrolera UR5
        self.publisher_ = self.create_publisher(
            JointTrajectory,
            '/scaled_joint_trajectory_controller/joint_trajectory',
            10
        )

        # Kierunek: 0 = brak klikniecia, 1 = w prawo (+), -1 = w lewo (-)
        self.direction = 0.0
        self.pan_angle = 0.0

        # Timer sterujacy ruchem co 0.5 s
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.get_logger().info('UR5 controller node started (kliknij gore lub dol okna)')

    def point_callback(self, msg):
        window_height = self.get_parameter('window_height').value
        middle_y = window_height / 2.0

        if msg.y < middle_y:
            if self.direction != 1.0:
                self.get_logger().info(f'Punkt powyzej srodka (y={msg.y:.0f} < {middle_y:.0f}) -> RUCH W PRAWO (+)')
            self.direction = 1.0
        else:
            if self.direction != -1.0:
                self.get_logger().info(f'Punkt ponizej srodka (y={msg.y:.0f} >= {middle_y:.0f}) -> RUCH W LEWO (-)')
            self.direction = -1.0

    def timer_callback(self):
        if self.direction == 0.0:
            return

        # Plynny obrot w wybranym kierunku z ograniczeniem do bezpiecznego zakresu [-2.5, 2.5] rad
        self.pan_angle += 0.15 * self.direction
        if self.pan_angle > 2.5:
            self.pan_angle = 2.5
        elif self.pan_angle < -2.5:
            self.pan_angle = -2.5

        traj = JointTrajectory()
        traj.joint_names = [
            'shoulder_pan_joint',
            'shoulder_lift_joint',
            'elbow_joint',
            'wrist_1_joint',
            'wrist_2_joint',
            'wrist_3_joint'
        ]

        point = JointTrajectoryPoint()
        point.positions = [self.pan_angle, -1.57, 1.57, -1.57, -1.57, 0.0]
        point.time_from_start = Duration(sec=0, nanosec=500000000)

        traj.points.append(point)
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
