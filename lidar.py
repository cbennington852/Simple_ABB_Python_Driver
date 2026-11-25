from pymodbus.client import ModbusTcpClient  # Or ModbusSerialClient for RTU
from typing import NamedTuple

class LIDAR_Data(NamedTuple):
    distance : int
    strength : int

class LIDAR:
    def __init__(self , ip_addr : str):
        self.client = ModbusTcpClient(ip_addr, port=8899)
        self.client.connect()

    def read(self):
        response = self.client.read_holding_registers(
            address=0, count=2 
        )
        distance = response.registers[0]
        strength = response.registers[1]
        return LIDAR_Data(
            distance=int(distance),
            strength=int(strength)
        )

    def __del__(self):
        self.client.close()
        

if __name__ == "__main__":
    lidar = LIDAR("10.1.1.58")
    print(lidar.read())
