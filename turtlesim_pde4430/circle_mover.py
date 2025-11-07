"""ROS 2 node that moves TurtleSim in a circle of a fixed radius.

Publishes geometry_msgs/Twist messages on /turtle1/cmd_vel with a configurable
angular speed and a fixed radius. Run with:

  ros2 run turtlesim_pde4430 circle_mover

Start turtlesim first (e.g. `ros2 run turtlesim turtlesim_node`).
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import math


class CircleMover(Node):
    def __init__(self):
        super().__init__('circle_mover')
        self._pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        # declare a parameter for the radius
        self.declare_parameter('radius', 2.0)
        self._radius = self.get_parameter('radius').value
        self.get_logger().info(f'Moving in a circle with radius={self._radius}')
        self._timer = self.create_timer(0.1, self._timer_callback)
        self._angular_speed = 1.0  # radians per second

    def _timer_callback(self):
        msg = Twist()
        msg.linear.x = self._angular_speed * self._radius
        msg.angular.z = self._angular_speed
        self._pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    circle_mover = CircleMover()
    rclpy.spin(circle_mover)
    circle_mover.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()