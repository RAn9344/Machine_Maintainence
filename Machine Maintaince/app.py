import re
import serial
import time

ser = serial.Serial("COM20", 9600, timeout=1)
time.sleep(2)

print("Waiting for hardware data...")

pattern = re.compile(r"T(\d+)S(\d+)C(\d+)")
buffer = ""

def check_and_send(C, T, S):
    if C == 1 or S == 1 or T > 45:
        print("⚠️ ABNORMAL -> sending 1 to hardware")
        ser.write(b"1")
    else:
        print("Normal -> sending 0 to hardware")
        ser.write(b"0")

try:
    while True:
        chunk = ser.read(ser.in_waiting or 1).decode(errors="ignore")
        if not chunk:
            continue

        buffer += chunk
        last_end = 0

        for m in pattern.finditer(buffer):
            T = int(m.group(1))
            S = int(m.group(2))
            C = int(m.group(3))

            print(f"\nReceived values -> T:{T}  S:{S}  C:{C}")
            check_and_send(C, T, S)

            last_end = m.end()

        buffer = buffer[last_end:]

except KeyboardInterrupt:
    print("\nStopped")

ser.close()
