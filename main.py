import threading
import time
import can
mpa=0;
last=0
# 建立 virtual bus
def main():
    global mpa
    while True:
        mpa = float(input('now mpa'))
        time.sleep(10)

# Sender 節點
def sender():
    bus = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
    i = 0
    while True:

        if mpa!=0:
            msg = can.Message(arbitration_id=0x123,
                              data=[(int(mpa*10)>>8)& 0xFF,(int(mpa*10))& 0xFF % 256, i, 0x55],
                              is_extended_id=False)
            bus.send(msg)
            print(mpa)
        #print(f"Sender sent: {msg}")
        i += 1

        time.sleep(10)

# Receiver 節點
def receiver():
    global last
    rc = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
    for msg in rc:
        print(f"Receiver got: {msg}")
        if(msg.timestamp-last>20):
            print('waring')
        last=msg.timestamp

# 建立執行緒
t_main= threading.Thread(target=main, daemon=True)
t_sender = threading.Thread(target=sender, daemon=True)
t_receiver = threading.Thread(target=receiver, daemon=True)

# 啟動執行緒
t_main.start()
t_sender.start()
t_receiver.start()

try:
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    print("Stopping all nodes...")
finally:
    bus.shutdown()
    print("Bus properly shut down.")


