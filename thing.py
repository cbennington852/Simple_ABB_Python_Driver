from pymodbus.client import ModbusTcpClient  # Or ModbusSerialClient for RTU

# 1. Connect to the device (replace with your IP/port or serial settings)
client = ModbusTcpClient("10.1.1.134", port=8899)
client.connect()


    # Attempt to read 1 holding register
response = client.read_holding_registers(
    address=0, count=4 
)

print(response)

client.close()
