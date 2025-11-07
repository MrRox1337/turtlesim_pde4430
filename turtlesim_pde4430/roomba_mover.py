import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from enum import Enum, auto
import math

class State(Enum):
    """
    Enum to define the different states of the Roomba's logic.
    """
    MOVING_STRAIGHT = auto()
    SIDESTEP_TURN_1 = auto()
    SIDESTEP_MOVE = auto()
    SIDESTEP_TURN_2 = auto()
    BOUNDARY_TURN = auto()

class RoombaMover(Node):
    """
    A ROS 2 Node that commands the turtlesim to sweep the entire area
    in an efficient boustrophedon (lawnmower) pattern.
    
    It uses a state machine and pose feedback to detect walls and transition
    between states (moving, turning, side-stepping).
    """

    def __init__(self):
        super().__init__('roomba_mover')
        
        # --- Constants ---
        self.LIN_VEL = 2.0             # Constant linear velocity (m/s)
        self.ANG_VEL_90 = 1.50         # Angular velocity for 90-deg turns (rad/s)
        self.ANG_VEL_180 = 3.00       # Angular velocity for 180-deg turns (rad/s)
        
        self.WALL_MARGIN = 0.5         # How close to get to the wall (m)
        self.SIDESTEP_DISTANCE = 1.0   # How far to move for the next "row" (m)
        
        # Calculate durations based on velocities
        # Time = Distance / Velocity
        self.TURN_90_DURATION_S = 1.0  # 1.5 rad/s * 1.0s = 1.5 rad (~90 deg)
        self.TURN_180_DURATION_S = 1.0 # 3.00 rad/s * 1.0s = 3.00 rad (~180 deg)
        
        # We sidestep at half speed for more control
        self.SIDESTEP_VEL = self.LIN_VEL / 2.0
        self.SIDESTEP_DURATION_S = self.SIDESTEP_DISTANCE / self.SIDESTEP_VEL

        self.THETA_TOLERANCE = 0.2 # Radians of tolerance for checking orientation

        # TurtleSim world boundaries
        self.MAX_X = 11.0 - self.WALL_MARGIN
        self.MIN_X = 0.0 + self.WALL_MARGIN
        self.MAX_Y = 11.0 - self.WALL_MARGIN
        self.MIN_Y = 0.0 + self.WALL_MARGIN

        # --- State Variables ---
        self._current_pose = None
        self._state = State.MOVING_STRAIGHT
        self._current_turn_sign = 1.0  # 1.0 for CCW, -1.0 for CW
        # Get the time when the current state was entered
        self._state_start_time = self.get_clock().now()
 
        # --- ROS 2 Setup ---
        # Publisher for velocity commands
        self._publisher = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        
        # Subscriber for turtle's position
        self._subscriber = self.create_subscription(
            Pose, 
            'turtle1/pose', 
            self._pose_callback, 
            10)
        
        # Main logic timer (runs at 20 Hz)
        self._timer = self.create_timer(0.05, self._move_callback)
        
        self.get_logger().info('RoombaMover (Boustrophedon) node started.')
        self.get_logger().info('Turtle will move straight until it hits a wall, then begin pattern.')


    def _pose_callback(self, msg):
        """
        Callback function to store the turtle's current pose.
        """
        self._current_pose = msg


    def _transition_state(self, new_state: State):
        """
        Helper function to log state transitions and reset the state timer.
        """
        self.get_logger().info(f'Transitioning from {self._state.name} to {new_state.name}')
        self._state = new_state
        self._state_start_time = self.get_clock().now()


    def _move_callback(self):
        """
        The main logic loop, run by the timer.
        This function implements the state machine.
        """
        # Wait until we have pose data
        if self._current_pose is None:
            return

        twist_msg = Twist()
        now = self.get_clock().now()
        elapsed_state_time = (now - self._state_start_time).nanoseconds / 1e9

        x = self._current_pose.x
        y = self._current_pose.y
        theta = self._current_pose.theta

        # Normalize theta to be between -pi and pi for easier checking
        while theta > math.pi:
            theta -= 2.0 * math.pi
        while theta < -math.pi:
            theta += 2.0 * math.pi
        
        # --- State Machine Logic ---

        if self._state == State.MOVING_STRAIGHT:
            
            # Check for top/bottom walls first (these are independent of theta)
            if (y > self.MAX_Y or y < self.MIN_Y):
                # Hit a top/bottom wall. Just turn around.
                self.get_logger().info('Hit top/bottom wall, turning 180.')
                self._transition_state(State.BOUNDARY_TURN)
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_180
            
            # Check for right wall (MAX_X)
            # We are facing right if theta is around 0 radians
            elif (x > self.MAX_X) and (abs(theta) < self.THETA_TOLERANCE):
                self.get_logger().info('Hit right wall, starting maneuver.')
                self._transition_state(State.SIDESTEP_TURN_1)
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_90 * self._current_turn_sign
            
            # Check for left wall (MIN_X)
            # We are facing left if theta is around pi or -pi radians
            # Note: 3.0 is our 'pi', so we check if we're close to it
            elif (x < self.MIN_X) and (abs(theta) > (3.0 - self.THETA_TOLERANCE)):
                self.get_logger().info('Hit left wall, starting maneuver.')
                self._transition_state(State.SIDESTEP_TURN_1)
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_90 * self._current_turn_sign

            else:
                # No wall collision detected (or not facing the wall),
                # so keep moving straight
                twist_msg.linear.x = self.LIN_VEL
                twist_msg.angular.z = 0.0

        elif self._state == State.SIDESTEP_TURN_1:
            # We are in the first 90-degree turn
            if elapsed_state_time > self.TURN_90_DURATION_S:
                # Turn complete, now move to the next row
                self._transition_state(State.SIDESTEP_MOVE)
                twist_msg.linear.x = self.SIDESTEP_VEL
                twist_msg.angular.z = 0.0
            else:
                # Continue turning
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_90 * self._current_turn_sign

        elif self._state == State.SIDESTEP_MOVE:
            # We are moving "up" or "down" to the next row
            if elapsed_state_time > self.SIDESTEP_DURATION_S:
                # Sidestep complete, start the second turn
                self._transition_state(State.SIDESTEP_TURN_2)
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_90 * self._current_turn_sign
            else:
                # Continue sidestepping
                twist_msg.linear.x = self.SIDESTEP_VEL
                twist_msg.angular.z = 0.0

        elif self._state == State.SIDESTEP_TURN_2:
            # We are in the second 90-degree turn
            if elapsed_state_time > self.TURN_90_DURATION_S:
                # Turn complete, resume moving straight
                self._transition_state(State.MOVING_STRAIGHT)
                twist_msg.linear.x = self.LIN_VEL
                twist_msg.angular.z = 0.0

                # *** FLIP THE TURN DIRECTION FOR THE NEXT PASS ***
                self._current_turn_sign *= -1.0
                direction = "CCW (up)" if self._current_turn_sign > 0 else "CW (down)"
                self.get_logger().info(f'Next sidestep will be: {direction}')
            else:
                # Continue turning
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_90 * self._current_turn_sign

        elif self._state == State.BOUNDARY_TURN:
            # We are doing a 180-degree turn
            if elapsed_state_time > self.TURN_180_DURATION_S:
                # Turn complete, resume moving straight
                self._transition_state(State.MOVING_STRAIGHT)
                twist_msg.linear.x = self.LIN_VEL
                twist_msg.angular.z = 0.0
            else:
                # Continue turning
                twist_msg.linear.x = 0.0
                twist_msg.angular.z = self.ANG_VEL_180
        
        # Publish the command for the current state
        self._publisher.publish(twist_msg)


def main(args=None):
    rclpy.init(args=args)
    
    roomba_mover = RoombaMover()
    
    try:
        rclpy.spin(roomba_mover)
    except KeyboardInterrupt:
        pass
    finally:
        # Stop the turtle before shutting down
        roomba_mover.get_logger().info('Stopping turtle movement...')
        stop_twist = Twist()
        roomba_mover._publisher.publish(stop_twist)
        
        roomba_mover.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()