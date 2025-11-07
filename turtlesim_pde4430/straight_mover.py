"""Simple ROS 2 node that moves turtlesim in a straight line.

Publishes geometry_msgs/Twist messages on /turtle1/cmd_vel with a configurable
linear_x parameter (default 2.0). Run with:

  ros2 run turtlesim_pde4430 straight_mover

Start turtlesim first (e.g. `ros2 run turtlesim turtlesim_node`).
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class StraightMover(Node):
    def __init__(self):
        super().__init__('straight_mover')
        self._pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        # declare a parameter so users can override speed when launching
        self.declare_parameter('linear_x', 2.0)
        self._linear_x = self.get_parameter('linear_x').value
        self.get_logger().info(f'Moving straight with linear_x={self._linear_x}')
        self._timer = self.create_timer(0.1, self._timer_callback)

    def _timer_callback(self):
        msg = Twist()
        msg.linear.x = float(self._linear_x)
        msg.angular.z = 0.0
        self._pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = StraightMover()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # publish zero velocity once before shutdown to stop the turtle
        stop = Twist()
        node._pub.publish(stop)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
