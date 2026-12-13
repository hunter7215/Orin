
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32, Bool
from rclpy.qos import qos_profile_sensor_data


class ObstacleAvoidance(Node):

    def __init__(self):
        super().__init__('obstacle_avoidance')

        self.threshold = 0.8
        self.front_angle = math.radians(30)

        self.distance_pub = self.create_publisher(
            Float32, '/obstacle_distance', 10)

        self.status_pub = self.create_publisher(
            Bool, '/obstacle_detected', 10)

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        self.last_status = None

        self.get_logger().info(
            'Obstacle Avoidance Node Started')

    def scan_callback(self, msg):

        front_distances = []

        for i, distance in enumerate(msg.ranges):

            angle = msg.angle_min + i * msg.angle_increment

            if abs(angle) <= self.front_angle:

                if (math.isfinite(distance)
                        and msg.range_min <= distance <= msg.range_max):

                    front_distances.append(distance)

        if front_distances:
            min_distance = min(front_distances)
        else:
            min_distance = float('inf')

        detected = min_distance < self.threshold

        distance_msg = Float32()
        distance_msg.data = float(min_distance)

        status_msg = Bool()
        status_msg.data = detected

        self.distance_pub.publish(distance_msg)
        self.status_pub.publish(status_msg)

        if detected != self.last_status:
            if detected:
                self.get_logger().warn(
                    f'Obstacle detected! Distance: {min_distance:.2f} m')
            else:
                self.get_logger().info(
                    'Front detection zone clear')

            self.last_status = detected


def main(args=None):

    rclpy.init(args=args)

    node = ObstacleAvoidance()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
