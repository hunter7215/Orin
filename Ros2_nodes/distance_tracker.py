import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math

class DistanceTracker(Node):
    def __init__(self):
        super().__init__('distance_tracker')
        self.previous_x = None
        self.previous_y = None
        self.distance = 0.0
        self.subscription = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        print("Distance tracking started...")

    def odom_callback(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        if self.previous_x is not None:
            dx = x - self.previous_x
            dy = y - self.previous_y
            self.distance += math.sqrt(dx**2 + dy**2)

        self.previous_x = x
        self.previous_y = y

        print(f"\rDistance travelled: {self.distance:.2f} m",
              end="", flush=True)

def main():
    rclpy.init()
    node = DistanceTracker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        print(f"\nFinal distance: {node.distance:.2f} m")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
