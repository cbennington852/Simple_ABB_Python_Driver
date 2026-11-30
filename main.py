from ABB_Robot import ABB_Robot , CartesianPoint , JointTarget
import time

robot = ABB_Robot(
    ROBOT_IP = "10.1.1.130",
    username = "Admin",
    password = "robotics",
    TASK = "T_ROB1",
    MODULE = "MainModule"
)

print(robot.get_joint_pose())

print(robot.get_cartesian_pose())

