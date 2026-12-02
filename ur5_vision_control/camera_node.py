#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
from cv_bridge import CvBridge
import cv2
import numpy as np


class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__('camera_node')
        self.window_name = "camera"
        self.bridge = CvBridge()

        # Parametr specyfikujacy dlugosc boku kwadratu (Zadanie 4)
        self.declare_parameter('square_size', 200)

        # Subskrybent obrazu z kamery oraz publikator punktu klikniecia /point (Zadanie 3)
        self.subscription = self.create_subscription(
            Image, 'image_raw', self.listener_callback, 10
        )
        self.point_publisher = self.create_publisher(Point, '/point', 10)

        self.point = None
        self.latest_frame = None

        # Timer odswiezajacy okno (dziala zarowno z kamera, jak i na czarnym tle 512x700)
        self.timer = self.create_timer(0.03, self.display_callback)
        self.get_logger().info('Camera node started')

    def listener_callback(self, image_data):
        self.latest_frame = self.bridge.imgmsg_to_cv2(image_data, "bgr8")

    def display_callback(self):
        if self.latest_frame is not None:
            cv_image = self.latest_frame.copy()
        else:
            cv_image = np.zeros((512, 700, 3), np.uint8)

        square_size = self.get_parameter('square_size').value

        if self.point is not None:
            cv2.rectangle(
                cv_image,
                self.point,
                (self.point[0] + square_size, self.point[1] + square_size),
                (0, 255, 0),
                3
            )

        cv2.imshow(self.window_name, cv_image)
        cv2.waitKey(1)
        cv2.setMouseCallback(self.window_name, self.draw_rectangle)

    def draw_rectangle(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.point = (x, y)
            msg = Point()
            msg.x = float(x)
            msg.y = float(y)
            msg.z = 0.0
            self.point_publisher.publish(msg)
            self.get_logger().info(f'Opublikowano na /point: x={x}, y={y}')


def main(args=None):
    rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()
    try:
        rclpy.spin(minimal_subscriber)
    except KeyboardInterrupt:
        pass
    minimal_subscriber.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
