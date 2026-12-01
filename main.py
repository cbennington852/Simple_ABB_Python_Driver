from ABB_Robot import ABB_Robot , CartesianPoint , JointTarget
import time

with  ABB_Robot(
    ROBOT_IP = "10.1.1.59",
    username = "Admin",
    password = "robotics",
    TASK = "T_ROB1",
    MODULE = "MainModule"
) as robot:

    print(robot.get_joint_pose())

    print(robot.get_cartesian_pose())

    print("Done!")

    example_1 = CartesianPoint(x=-418.75, y=18.9896, z=716.187, q1=0.0434374, q2=-0.732792, q3=-0.0799505, q4=0.674342)
    example_2 = CartesianPoint(x=-418.75, y=18.9896, z=516.187, q1=0.0434374, q2=-0.732792, q3=-0.0799505, q4=0.674342)

    robot.move_to_cartesian_pose(example_1)
    robot.move_to_cartesian_pose(example_2)
    robot.move_to_cartesian_pose(example_1)
    robot.move_to_cartesian_pose(example_2)
    robot.move_to_cartesian_pose(example_1)
    robot.move_to_cartesian_pose(example_2)

