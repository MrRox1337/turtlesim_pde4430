import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import math
import time

class FigureEightMover(Node):
    """
    A ROS 2 Node that commands the turtlesim to move in a figure-eight pattern.

    This version implements the figure-eight by alternating between a fixed-radius
    clockwise circle and a fixed-radius counter-clockwise circle after a set time.
    """

    def __init__(self):
        super().__init__('figure8_mover')
        
        # 1. Constants for the figure-eight motion (Two tangent circles)
        self.LINEAR_VELOCITY = 2.0      # Forward speed (m/s) - Constant magnitude for both loops
        self.ANGULAR_MAGNITUDE = 1.0    # Magnitude of angular speed (rad/s)
        
        # Calculate time required to complete one full revolution (2*pi radians)
        # Time = Total Angle / Angular Speed Magnitude
        # With ANGULAR_MAGNITUDE = 1.0, this is 2*pi seconds (approx 6.28s)
        self.LOOP_DURATION = (2.0 * math.pi) / self.ANGULAR_MAGNITUDE  
        
        # 2. State variables for loop switching
        self.start_time = time.time()             # Time when the current loop segment started
        self.current_angular_z = self.ANGULAR_MAGNITUDE # Start with a positive angular velocity (CCW loop)

        # 3. Publisher setup
        self.publisher_ = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        
        # 4. Timer setup for periodic publishing
        self.timer_period = 0.05  # Publish commands at 20 Hz
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        
        radius = self.LINEAR_VELOCITY / self.ANGULAR_MAGNITUDE
        self.get_logger().info('FigureEightMover node started (State-Based Loop). Radius per circle: %.2f m' % radius)
        self.get_logger().info('Switching direction every %.2f seconds.' % self.LOOP_DURATION)


    def timer_callback(self):
        """
        Called periodically by the timer to calculate and publish the Twist message.
        Checks if the current loop time has expired and flips the angular velocity sign if needed.
        """
        
        elapsed_time = time.time() - self.start_time

        # Check if the time for one full loop has expired
        if elapsed_time >= self.LOOP_DURATION:
            # 1. Flip the direction of the angular velocity
            self.current_angular_z *= -1.0
            
            # 2. Reset the timer for the next loop segment
            self.start_time = time.time()
            
            # Log the change
            direction = "clockwise" if self.current_angular_z < 0 else "counter-clockwise"
            self.get_logger().info('Loop completed. Switching to %s motion.' % direction)

        # Create the Twist message
        twist_msg = Twist()
        
        # Set constant forward linear velocity
        twist_msg.linear.x = self.LINEAR_VELOCITY
        
        # Set the current angular velocity (positive or negative)
        twist_msg.angular.z = self.current_angular_z
        
        # Publish the command
        self.publisher_.publish(twist_msg)


def main(args=None):
    # Initialize the ROS client library
    rclpy.init(args=args)
    
    # Create the node
    mover_node = FigureEightMover()
    
    # Spin the node to process callbacks (like the timer)
    try:
        rclpy.spin(mover_node)
    except KeyboardInterrupt:
        pass  # Allow clean shutdown on Ctrl+C
    finally:
        # Stop the turtle before shutting down
        mover_node.get_logger().info('Stopping turtle movement...')
        stop_twist = Twist()
        mover_node.publisher_.publish(stop_twist)
        
        # Clean up
        mover_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()