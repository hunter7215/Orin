import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from ultralytics import YOLO


class YoloDetector(Node):

    def __init__(self):
        super().__init__('yolo_detector')

        self.bridge = CvBridge()

        # Load YOLOv8 nano model
        self.model = YOLO('/workspace/yolov8n.pt')

        # Subscribe to Gazebo camera
        self.subscription = self.create_subscription(
            Image,
            '/hospital_camera/image_raw',
            self.image_callback,
            10
        )

        # Publish detection output
        self.publisher = self.create_publisher(
            Image,
            '/yolo/detection_image',
            10
        )

        self.get_logger().info('YOLO detector node started')

    def image_callback(self, msg):

        try:
            frame = self.bridge.imgmsg_to_cv2(
                msg, desired_encoding='bgr8'
            )

            results = self.model(frame, verbose=False)

            annotated_frame = results[0].plot()

            output_msg = self.bridge.cv2_to_imgmsg(
                annotated_frame, encoding='bgr8'
            )

            output_msg.header = msg.header

            self.publisher.publish(output_msg)

            self.get_logger().info('YOLO detection published')

        except Exception as e:
            self.get_logger().error(str(e))


def main(args=None):

    rclpy.init(args=args)

    node = YoloDetector()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
