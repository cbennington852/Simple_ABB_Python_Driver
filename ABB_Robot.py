from pymodbus.client import ModbusTcpClient
import time
import numpy as np
from typing import NamedTuple

class ABB_Robot_Error(Exception):
    pass

class RobotSystemState(NamedTuple):
    motors_on : bool
    auto_on : bool
    cycle_on : bool
    execution_error : bool

class CartesianPoint:
    def __init__(self, x, y, z, rz, ry, rx):
        self.x = x
        self.y = y
        self.z = z
        self.rz = rz
        self.ry = ry
        self.rx = rx

    def __str__(self):
        return (f"CartesianPoint(x={self.x}, y={self.y}, z={self.z}, "
            f"rz={self.rz}, ry={self.ry}, rx={self.rx})")

class JointTarget:
    def __init__(self, rax_1, rax_2, rax_3, rax_4, rax_5, rax_6):
        self.rax_1 = rax_1
        self.rax_2 = rax_2
        self.rax_3 = rax_3
        self.rax_4 = rax_4
        self.rax_5 = rax_5
        self.rax_6 = rax_6
    def __str__(self):
        return (f"JointTarget(rax_1={self.rax_1}, rax_2={self.rax_2}, rax_3={self.rax_3}, "
                f"rax_4={self.rax_4}, rax_5={self.rax_5}, rax_6={self.rax_6})")

class ABB_Robot():

    # !********************COIL ADDRESS TABLE*********************
    # ! Type     Address   Access      Description
    # ! Coil     0-15      Read        DO Signals  [0]MotorsOn  [1]AutoOn  [2]CycleOn  [3]ExecutionError
    # ! Coil     16-31     Read&Write  DI Signals, [16]MotorsOn [17]MotorsOff [18]PPToMain [19]Start [20]Stop 
    # ! Coil     32-95     Read        DO Signals
    # ! Coil     96-159    Read&Write  DI Signals
    # !***********************************************************

    # !*******************REGS ADDRESS TABLE**********************
    # ! Type     Format     Modbus Address   Access      Description
    # ! Regs     Uint16     0-37             Read        0-37 read-only system holding register, reserved for robot system data,follow IEEE754, 2 Regs => 1 float32
    # !                                                  [0][1]ROB1_J1    [2][3]ROB1_J2    [4][5]ROB1_J3    [6][7]ROB1_J4    [8][9]ROB1_J5   [10][11]ROB1_J6
    # !                                                  [12][13]ROB1_EXA [14][15]ROB1_EXB [16][17]ROB1_EXC [18][19]ROB1_EXD [20][21]ROB1_EXE [22][23]ROB1_EXF
    # !                                                  [24][25]ROB1_X   [26][27]ROB1_Y   [28][29]ROB1_Z   [30][31]ROB1_Rz  [32][33]ROB1_Ry  [34][35]ROB1_Rx  [36][37]ROB1_v
    # ! Regs     Uint16    38-49             Read        read-only system holding register,, reserved for robot system data,follow IEEE754, 2 Regs => 1 float32
    # ! Regs     Uint16    50-149            Read        read-only user-Send holding register
    # ! Regs     Uint16    150-299           Write       read/write user-Rcev holding register
    # !************************************************************

    def __init__(self,
            ip_address : str
        ):
        self.ip_address = ip_address
        self.client = ModbusTcpClient(ip_address)
        self.client.connect()

    def __del__(self):
        self.client.close()

    # NOTE:
        # 2 Regs => 1 float32
        # They are packing bytes
    
    @staticmethod
    def _convert_uint16_to_float32(uint_array : list[int]) -> float:
        raw_bytes = np.array(uint_array, dtype=np.uint16)  # Bits representing 2.0
        float32_val = raw_bytes.view(np.float32)
        return float(float32_val[0])

    @staticmethod
    def _convert_float32_to_unit16(float_val : float) -> list[int]:
        float_arr = np.array([float_val], dtype=np.float32)
        uint16_arr = float_arr.view(np.uint16).reshape(-1, 2)
        print(uint16_arr)
        return [int(uint16_arr[0][0]) , int(uint16_arr[0][1])]

    def _read_encoded_registers_as_float(self , address, count=2) -> float:
        response = self.client.read_holding_registers(address=address, count=count)
        print(f"Input Registers :{response.registers}")
        return ABB_Robot._convert_uint16_to_float32(list(response.registers))


    def get_current_cartesian(self) -> CartesianPoint:
        result = self.client.read_holding_registers(address=24, count=12)
        if not result.isError():
            return CartesianPoint(
            #    [24][25]ROB1_X   [26][27]ROB1_Y   [28][29]ROB1_Z   [30][31]ROB1_Rz  [32][33]ROB1_Ry  [34][35]ROB1_Rx  [36][37]ROB1_v
                x=self.client.convert_from_registers(result.registers[0:2], data_type=self.client.DATATYPE.FLOAT32),
                y=self.client.convert_from_registers(result.registers[2:4], data_type=self.client.DATATYPE.FLOAT32),
                z=self.client.convert_from_registers(result.registers[4:6], data_type=self.client.DATATYPE.FLOAT32),
                rz=self.client.convert_from_registers(result.registers[6:8], data_type=self.client.DATATYPE.FLOAT32),
                ry=self.client.convert_from_registers(result.registers[8:10], data_type=self.client.DATATYPE.FLOAT32),
                rx=self.client.convert_from_registers(result.registers[10:12], data_type=self.client.DATATYPE.FLOAT32),
            )
        else:
            raise ABB_Robot_Error(f"Unable to read holding registers")

    def get_speed(self) -> float:
        return self._read_encoded_registers_as_float(37)

    def get_current_joint_pose(self) -> JointTarget:
        result = self.client.read_holding_registers(address=0, count=12)
        if not result.isError():
            return JointTarget(
                # [0][1]ROB1_J1    [2][3]ROB1_J2    [4][5]ROB1_J3    [6][7]ROB1_J4    [8][9]ROB1_J5   [10][11]ROB1_J6
                rax_1=self.client.convert_from_registers(result.registers[0:2], data_type=self.client.DATATYPE.FLOAT32),
                rax_2=self.client.convert_from_registers(result.registers[2:4], data_type=self.client.DATATYPE.FLOAT32),
                rax_3=self.client.convert_from_registers(result.registers[4:6], data_type=self.client.DATATYPE.FLOAT32),
                rax_4=self.client.convert_from_registers(result.registers[6:8], data_type=self.client.DATATYPE.FLOAT32),
                rax_5=self.client.convert_from_registers(result.registers[8:10], data_type=self.client.DATATYPE.FLOAT32),
                rax_6=self.client.convert_from_registers(result.registers[10:12], data_type=self.client.DATATYPE.FLOAT32),
            )
        else:
            raise ABB_Robot_Error(f"Unable to read holding registers")


    PROGRAM_STATES = {
        "NO_INSTRUCTION" : 0,
        "LINEAR_CARTESIAN_MOVE" : 1,
        "JOINT_MOVE" : 2,
        "JOINT_CARTESIAN_MOVE" : 3
    }
    RPC_ADDRESS = 150
    DONE_WITH_RPC_ADDRESS = 32


    def _check_if_done_with_rpc(self) -> bool:
        result = self.client.read_holding_registers(address=82, count=1)
        return bool(int(result.registers[0]))

    def _get_rpc_state(self):
        response = self.client.read_holding_registers(self.RPC_ADDRESS , count=1)
        return response.registers[0]

    def _set_rpc_state(self , new_state : int):
        response = self.client.write_register(self.RPC_ADDRESS , new_state)
        print(f"Response: {response}")

    def set_speed_state(self , new_speed : str):
        speed_state_maps = {
            "v50" : 1,
            "v100" : 2,
            "v200" : 3,
            "v500" : 4,
            "v1000" : 5
        }

        if type(new_speed) != str:
            raise ABB_Robot_Error(f"Error: {new_speed} is not a valid speed. The type is string. Please choose from one in the list --- {speed_state_maps.keys()}")

        if new_speed not in speed_state_maps:
            raise ABB_Robot_Error(f"Error: {new_speed} is not a valid speed. Please choose from one in the list --- {speed_state_maps.keys()}")

        self.client.write_register(
            151 , speed_state_maps[new_speed]
        )


    @staticmethod
    def _sleep_for_milliseconds(milliseconds_to_sleep : int):
        time.sleep(milliseconds_to_sleep / 1000)

    def _wait_until_no_op(self):
        while not self._check_if_done_with_rpc():
            ABB_Robot._sleep_for_milliseconds(200)
            # Crash if robot errors mid way thru.
            self.crash_if_robot_is_error()

    def move_to_cartesian(self , cartesian_coords : CartesianPoint , movement_type : str = "linear"):
        self.crash_if_robot_is_error()
        # RPC_State := MbReadRecvUsrRegUint16(151); ! Modbus 151 is machine state
        # reg_1 := MbReadRecvUsrRegFloat32(162) ! reg 162 - 163
        # reg_2 := MbReadRecvUsrRegFloat32(164) ! reg 164 - 165
        # reg_3 := MbReadRecvUsrRegFloat32(166) ! reg 166 - 167
        # reg_4 := MbReadRecvUsrRegFloat32(168) ! reg 168 - 169
        # reg_5 := MbReadRecvUsrRegFloat32(170) ! reg 170 - 171
        # reg_6 := MbReadRecvUsrRegFloat32(172) ! reg 172 - 173

        # Write our position Data
        position_data = [
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.x),
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.y),
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.z),
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.rz),
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.ry),
            *ABB_Robot._convert_float32_to_unit16(cartesian_coords.rx),
        ]
        print(f"Positional Data --- {position_data}")
        self.client.write_registers(
            162 , position_data
        )

        if movement_type == "linear":
            self._set_rpc_state(ABB_Robot.PROGRAM_STATES['LINEAR_CARTESIAN_MOVE'])
        elif movement_type == "joint":
            self._set_rpc_state(ABB_Robot.PROGRAM_STATES['JOINT_CARTESIAN_MOVE'])
        else:
            raise ABB_Robot_Error("Error: Invalid movement type. Please choose either \"linear\" or \"joint\" ")

        # wait until no op.
        self._wait_until_no_op()


    

    def crash_if_robot_is_error(self):
        rob_state = self.read_robot_system_data()
        if rob_state.execution_error:
            raise ABB_Robot_Error("The ABB robot is currently in an error state, please check flex pendant for more details.")
        if rob_state.auto_on == False:
            raise ABB_Robot_Error("The ABB robot is not currently in Auto mode. Please use the flex pendant to set it to auto mode.")

    def read_robot_system_data(self) -> RobotSystemState:
        result = self.client.read_coils(address=0, count=32)

        if result.isError():
            raise ABB_Robot_Error("Unable to read robot system data.")

        # Extract the bit array list (booleans)
        coils = result.bits
        motors_on = coils[0]
        auto_on = coils[1]
        cycle_on = coils[2]
        execution_error = coils[3]
        return RobotSystemState(
            motors_on=motors_on,
            auto_on=auto_on,
            cycle_on=cycle_on,
            execution_error=execution_error
        )
    
