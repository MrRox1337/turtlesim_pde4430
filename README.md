Author: Aman Mishra
Module: PDE 4430 Mobile Robotics
University: Middlesex University Dubai

## Task 1: Discoveries

-   Answer 1: /teleop_turtle
-   Answer 2: geometry_msgs/msg/Twist
-   Answer 3: /cmd_vel is unknown because it only publishes on the user's prompts and not periodically.
-   Answer 4: turtlesim/msg/Pose
-   Answer 5:

```
r: 179
g: 184
b: 255
---
```

## Task 2: Autonomous Movement

Execute the following code first,

```
cd path/to/your/workspace/src
git clone https://github.com/MrRox1337/turtlesim_pde4430.git
cd ..
colcon build --symlink-install
```

After building the code, re-source underlay and overlay,

```
cd ~
source /opt/ros/jazzy/install/setup.bash
source install/setup.bash
```

Run turtlesim node to create simulation execution environment,

```
ros2 run turtlesim turtlesim_node
```

### straight_mover.py

To execute a constant linear motion on turtlesim,

```
ros2 run turtlesim_pde4430 straight_mover
```

Observe the linear movement on turtlesim
![straight_mover.py execution on turtlesim](resource/straight_mover.png)

### circle_mover.py

To execute a constant circular motion on turtlesim with a pre-defined radius size,

```
ros2 run turtlesim_pde4430 circle_mover
```

Observe the circular movement on turtlesim
![circle_mover.py execution on turtlesim](resource/circle_mover.png)

### figure8_mover.py

To execute a figure 8 movement on turtlesim,

```
ros2 run turtlesim_pde4430 figure8_mover
```

Observe the figure 8 movement pattern
![figure8_mover.py execution on turtlesim](resource/figure8_mover.png)

### roomba_mover.py

To execute a roomba sweep movement,

```
ros2 run turtlesim_pde4430 roomba_mover
```

Observe the roomba sweep pattern movement on turtlesim
![roomba_mover.py execution on turtlesim](resource/roomba_mover.png)

### swarm_mover.py

TBD

## Task 3: User input and advanced interaction

### speed_setter.py

The user can input a custom linear and angular velocity when a parameter is initialized

```
ros2 run turtlesim_pde4430 speed_setter --ros-args -p linear_x:=1.5 -p angular:=2.0
```

Be default, if a parameter is not mentioned in the run command, it will be set to 0.
