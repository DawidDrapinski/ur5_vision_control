#!/usr/bin/env python3
import cv2
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point


class CameraNode(Node):
    def __init__(self):
        super().__init__('camera_node')

        self.declare_parameter('camera_id', 0)
        camera_id = self.get_parameter('camera_id').value

        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            self.get_logger().error(f'Nie udalo sie otworzyc kamery ID={camera_id}')
            raise RuntimeError('Brak dostepu do kamery')

        self.publisher_ = self.create_publisher(Point, '/point', 10)
        self.last_click = None

        cv2.namedWindow('camera')
        cv2.setMouseCallback('camera', self.mouse_callback)

        self.timer = self.create_timer(0.03, self.timer_callback)
        self.get_logger().info(f'Uruchomiono camera_node dla kamery ID={camera_id}')

    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.last_click = (x, y)
            msg = Point()
            msg.x = float(x)
            msg.y = float(y)
            msg.z = 0.0
            self.publisher_.publish(msg)
            self.get_logger().info(f'Kliknieto punkt: x={x}, y={y}')

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.resize(frame, (512, 512))

        if self.last_click is not None:
            cv2.circle(frame, self.last_click, 6, (0, 255, 0), -1)

        cv2.imshow('camera', frame)
        cv2.waitKey(1)

    def destroy_node(self):
        if self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
