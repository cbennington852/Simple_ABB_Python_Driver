from ABB_Robot import ABB_Robot , CartesianPoint , JointTarget


robot = ABB_Robot('10.1.1.53')

print(robot.get_current_cartesian())

print(robot.get_speed())