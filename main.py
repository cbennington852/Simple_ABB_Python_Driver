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

    example_1 = CartesianPoint(x=-418.748, y=18.9912, z=516.176, q1=0.0434422, q2=-0.732799, q3=-0.0799548, q4=0.674333)
    example_2 = CartesianPoint(x=-418.75, y=18.9896, z=416.187, q1=0.0434374, q2=-0.732792, q3=-0.0799505, q4=0.674342)

    robot.move_to_cartesian_pose(example_1)
    robot.move_to_cartesian_pose(example_2)

    j_example_1 = JointTarget(rax_1=-17.3699, rax_2=13.9473, rax_3=-204.508, rax_4=104.282, rax_5=-20.4928, rax_6=63.0837)
    j_example_2 = JointTarget(rax_1=17.3699, rax_2=13.9473, rax_3=-204.508, rax_4=104.282, rax_5=-20.4928, rax_6=63.0837)

    robot.move_to_joint_pose(j_example_1)
    robot.move_to_joint_pose(j_example_2)


