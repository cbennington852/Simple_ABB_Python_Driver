from pymodbus.client import ModbusTcpClient
import time
import numpy as np

class CartesianPoint():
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

    def _convert_uint16_to_float32(uint_array : list[int]) -> float:
        raw_bytes = np.array(uint_array, dtype=np.uint16)  # Bits representing 2.0
        float32_val = raw_bytes.view(np.float32)
        return float(float32_val[0])

    def _read_encoded_registers_as_float(self , address, count=2) -> float:
        response = self.client.read_holding_registers(address=address, count=count)
        return ABB_Robot._convert_uint16_to_float32(response.registers)


    def get_current_cartesian(self) -> CartesianPoint:
        return CartesianPoint(
            x=self._read_encoded_registers_as_float(25),
            y=self._read_encoded_registers_as_float(27),
            z=self._read_encoded_registers_as_float(29),
            rz=self._read_encoded_registers_as_float(31),
            ry=self._read_encoded_registers_as_float(33),
            rx=self._read_encoded_registers_as_float(35),
        )

    def get_speed(self) -> float:
        return self._read_encoded_registers_as_float(37)

    def get_current_joint_pose(self) -> JointTarget:
        return JointTarget(
            rax_1=self._read_encoded_registers_as_float(1),
            rax_2=self._read_encoded_registers_as_float(3),
            rax_3=self._read_encoded_registers_as_float(5),
            rax_4=self._read_encoded_registers_as_float(7),
            rax_5=self._read_encoded_registers_as_float(9),
            rax_6=self._read_encoded_registers_as_float(11),
        )


    # Lets do some Definitions: Our Defined Registers we can use range from  150 - 299
    MODBUS_ADDRESSES = {
        "PROGRAM_STATE" : 200,
    }

    PROGRAM_STATES = {
        "NO_INSTRUCTION" : 0,
        "MOVE_L_CARTESIAN_MOVE" : 1,
        "MOVE_J_CARTESIAN_MOVE" : 2,
        
    }

    


# client.write_coil(1, True)
# result = client.read_coils(1)
# print(result.bits[0])


# MbServerRegsUint16[13-24] with Joint 7-12 value

# Read 10 holding registers starting at address 0
# client = ModbusTcpClient('10.1.1.53')
# client.connect()

# time.sleep(1)
# result = client.read_holding_registers(address=1, count=6)
# if not result.isError():
#     print(f"Register values: {result.registers}")
# else:
#     print(f"Read error: {result}")

# client.close()