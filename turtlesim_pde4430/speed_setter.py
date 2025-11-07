"""
ROS 2 node that moves TurtleSim based on configurable speeds.

This node declares 'linear_x' and 'angular_z' parameters, which can be set
at runtime to control the turtle's movement in real-time.

To run with default (zero) speeds:
  ros2 run <your_package_name> speed_setter

To run with initial speeds:
  ros2 run <your_package_name> speed_setter --ros-args -p linear_x:=1.5 -p angular_z:=0.8

To change the speed in real-time (from another terminal):
  ros2 param set /speed_setter linear_x 0.5
  ros2 param set /speed_setter angular_z -1.2
"""
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.exceptions import ParameterNotDeclaredException
from rcl_interfaces.msg import SetParametersResult
from geometry_msgs.msg import Twist

class SpeedSetter(Node):
    def __init__(self):
        super().__init__('speed_setter')
        
        # --- Parameters ---
        # Declare parameters and set default values
        self.declare_parameter('linear_x', 0.0)
        self.declare_parameter('angular_z', 0.0)
        
        # Get initial values
        self._linear_x = self.get_parameter('linear_x').value
        self._angular_z = self.get_parameter('angular_z').value
        
        # --- Parameter Callback ---
        # This callback is triggered *whenever* a parameter is changed
        self.add_on_set_parameters_callback(self._parameters_callback)
        
        # --- Publisher ---
        self._publisher = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        
        # --- Timer ---
        # Create a timer to publish the Twist message periodically
        self._timer = self.create_timer(0.1, self._timer_callback)
        
        self.get_logger().info(
            f"SpeedSetter node started. "
            f"Initial speeds: linear_x={self._linear_x}, angular_z={self._angular_z}"
        )
        self.get_logger().info(
            "Use 'ros2 param set /speed_setter <param_name> <value>' to change speeds."
        )

    def _parameters_callback(self, params):
        """
        This callback is triggered by ROS 2 when 'ros2 param set ...' is called.
        It updates the node's internal speed variables.
        """
        # Iterate over all parameters that were set
        for param in params:
            if param.name == 'linear_x':
                self._linear_x = param.value
                self.get_logger().info(f"Set linear.x speed to: {self._linear_x}")
            elif param.name == 'angular_z':
                self._angular_z = param.value
                self.get_logger().info(f"Set angular.z speed to: {self._angular_z}")
            else:
                # If a parameter was set that we didn't declare, reject it.
                self.get_logger().warn(f"Unknown parameter: {param.name}")
                return SetParametersResult(successful=False)
        
        # If all parameters were valid, accept the changes
        return SetParametersResult(successful=True)

    def _timer_callback(self):
        """
        This callback is triggered by the timer and publishes the
        current speed values as a Twist message.
        """
        msg = Twist()
        msg.linear.x = self._linear_x
        msg.angular.z = self._angular_z
        self._publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    speed_setter = SpeedSetter()
    rclpy.spin(speed_setter)
    
    # Cleanup
    speed_setter.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()