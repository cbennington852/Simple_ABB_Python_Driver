from ABB_Robot import ABB_Robot , CartesianPoint , JointTarget
import time

robot = ABB_Robot('10.1.1.53')

print(robot.get_current_cartesian())

print(robot.get_current_joint_pose())



print(f" RPC State:  {robot._get_rpc_state()}")

robot._set_rpc_state(2)

print(f" RPC State:  {robot._get_rpc_state()}")

robot._set_rpc_state(0)


# Move.
curr_cart = robot.get_current_cartesian()
curr_cart.z += 100
robot.move_to_cartesian(curr_cart)
while robot._get_rpc_state() != 0:
    time.sleep(0.3)
    print(f" RPC State:  {robot._get_rpc_state()}")

print(f" RPC State:  {robot._get_rpc_state()}")



# print(robot.get_speed())