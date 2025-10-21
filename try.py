import can
import time
import threading

# 全域 CAN 匯流排設定
BUS = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
VCU = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
rc = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)


# DBS 回饋資料表
DBS_FEEDBACK_DATA = [
    [0x142],
    [0, 3, 2, 3, 0.1, 5, 11, 1, 1, 0, 0],
    ['error', 'park_error', 'workmode', 'brakeACK', 'MCpress', 'pedalopeing',
     'ref_iq', 'pedalflag', 'estop', 'rollcounter', 'checksum'],
    [1, 1, 1, 1, 0.1, 1, 0.5, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, -20, 0, 0, 0, 0],
    [0, 6, 8, 16, 24, 32, 40, 48, 49, 52, 56],
    [1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 1]
]

# DBS 故障資料表
DBS_FAULT_CODEHUB = [
    [0x143],
    [16384, 16, 0, 6553.5, 0],
    ['Faultcode', 'waringcode', 'actualpress', 'angle', 'checksum'],
    [1, 1, 0.1, 0.1, 1],
    [0, 0, 0, 0, 0],
    [0, 24, 32, 40, 56],
    [3, 1, 1, 2, 1]
]

# VCU DBS 指令表
VCU_DBS_CMD = [
    [0x154],
    [0, 0, 1.1],
    ['DBS_valid', 'VCU_DBS_workmode', 'VCU_DBS_HP_Pressure'],
    [1, 1, 0.1],
    [0, 0, 0],
    [0, 8, 16],
    [1, 1, 1]
]

VCU_CMD_pre=[0,0,0]


def vcu_dbs_cmd_decode():
    global VCU_CMD_pre
    msg=rc.recv()
    if msg.arbitration_id==0x154:
        candata=msg.data
        """解碼 VCU DBS 指令."""
        data = [0, 0, 0]
        cansit = 0
        for i in range(len(VCU_DBS_CMD[2])):
            for j in range(VCU_DBS_CMD[6][i]):
                data[i] += candata[cansit] << (8 * (VCU_DBS_CMD[6][i] - j - 1))
                cansit += 1
            data[i] = (data[i] * VCU_DBS_CMD[3][i]) + VCU_DBS_CMD[4][i]
        print('VCU encode:', data)
        VCU_CMD_pre=data



def dbs_fault_codehub_decode():
    msg=rc.recv()
    if msg.arbitration_id==DBS_FAULT_CODEHUB[0][0]:
        candata=msg.data
        """解碼 DBS 故障資料."""
        data = [0, 0, 0, 0, 0]
        cansit = 0
        for i in range(len(DBS_FAULT_CODEHUB[2])):
            for j in range(DBS_FAULT_CODEHUB[6][i]):
                data[i] += candata[cansit] << (8 * (DBS_FAULT_CODEHUB[6][i] - j - 1))
                cansit += 1
            data[i] = (data[i] * DBS_FAULT_CODEHUB[3][i]) + DBS_FAULT_CODEHUB[4][i]
        print('dbs fault decode',data)


def dbs_feedback_decode():
    msg=rc.recv()
    if msg.arbitration_id==DBS_FEEDBACK_DATA[0][0]:
        candata=msg.data
        """解碼 DBS 回饋資料."""
        data = [0] * 11
        cansit = 0
        for i in range(len(DBS_FEEDBACK_DATA[2])):
            for j in range(DBS_FEEDBACK_DATA[6][i]):
                data[i] += candata[cansit] << (8 * (DBS_FEEDBACK_DATA[6][i] - j - 1))
                cansit += 1
            data[i] = ((data[i] + DBS_FEEDBACK_DATA[4][i]) * DBS_FEEDBACK_DATA[3][i])

            if i == 1:
                data[1] = (data[0] >> 6) & 3
                data[0] = data[0] & 3

            if i == 9:
                a_val = data[7]
                data[7] = a_val & 1
                data[8] = (a_val >> 1) & 1
                data[9] = (a_val >> 4) & 0xF
        print('dbs_feedbacK decode',data)


def vcu_dbs_cmd_code():
    """編碼 VCU DBS 指令並傳送."""
    data = [0, 0, 0]
    candata = [0] * 8
    for i in range(len(VCU_DBS_CMD[1])):
        data[i] = VCU_DBS_CMD[1][i] / VCU_DBS_CMD[3][i] - VCU_DBS_CMD[4][i]
        for j in range(VCU_DBS_CMD[6][i]):
            index = (VCU_DBS_CMD[5][i] // 8) + j
            candata[index] = int(data[i]) >> (8 * j) & 0xFF

    msg = can.Message(
        arbitration_id=VCU_DBS_CMD[0][0],
        data=candata,
        is_extended_id=False
    )
    VCU.send(msg)
    #print('code',data)



def dbs_fault_codehub_code():
    """編碼 DBS 故障資料並傳送."""
    data = [0] * 5
    candata = [0] * 8
    for i in range(len(DBS_FAULT_CODEHUB[1])):
        data[i] = DBS_FAULT_CODEHUB[1][i] / DBS_FAULT_CODEHUB[3][i] - DBS_FAULT_CODEHUB[4][i]
        for j in range(DBS_FAULT_CODEHUB[6][i]):
            index = (DBS_FAULT_CODEHUB[5][i] // 8) + j
            candata[index] = int(data[i]) >> (8 * j) & 0xFF
        if (DBS_FAULT_CODEHUB[5][i] // 8) == 7:
            candata[7] = candata[0] ^ candata[1] ^ candata[2] ^ candata[3] ^ \
                         candata[4] ^ candata[5] ^ candata[6]

    msg = can.Message(
        arbitration_id=0x143,
        data=candata,
        is_extended_id=False
    )
    BUS.send(msg)


def dbs_feedback_code(timestamp):
    """編碼 DBS 回饋資料並傳送."""
    data = [0] * 11
    candata = [0] * 8
    for i in range(len(DBS_FEEDBACK_DATA[1])):
        data[i] = DBS_FEEDBACK_DATA[1][i] / DBS_FEEDBACK_DATA[3][i] - DBS_FEEDBACK_DATA[4][i]
        index = DBS_FEEDBACK_DATA[5][i] // 8
        shift = DBS_FEEDBACK_DATA[5][i] % 8
        candata[index] = int((int(data[i]) << shift) + candata[index])

        if DBS_FEEDBACK_DATA[5][i] == 52:
            candata[6] += (timestamp % 15) << 4
        if DBS_FEEDBACK_DATA[5][i] // 8 == 7:
            candata[7] = candata[0] ^ candata[1] ^ candata[2] ^ candata[3] ^ \
                         candata[4] ^ candata[5] ^ candata[6]

    msg = can.Message(
        arbitration_id=0x142,
        data=candata,
        is_extended_id=False
    )
    BUS.send(msg)

def dbs_main():
    t=0
    while True:
        dbs_feedback_code(t)
        dbs_fault_codehub_code()
        vcu_dbs_cmd_decode()
        DBS_FEEDBACK_DATA[1][4]=VCU_CMD_pre[2]
        dbs_feedback_code(t)
        t+=1
        time.sleep(1)
def vcu_main():
    while True:
        vcu_dbs_cmd_code()
        dbs_feedback_decode()
        dbs_fault_codehub_decode()
        time.sleep(1)
def control():
    while True:
        pressure=float(input('pressure'))
        VCU_DBS_CMD[1][2]=pressure
        vcu_dbs_cmd_code()
        time.sleep(1)
def main():
    """主程式入口."""
    sender_thread = threading.Thread(target=dbs_main, daemon=True)
    receiver_thread = threading.Thread(target=vcu_main, daemon=True)
    shutdown_thread = threading.Thread(target=control, daemon=True)
    sender_thread.start()
    receiver_thread.start()
    shutdown_thread.start()

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Stopping all nodes...")
    finally:
        BUS.shutdown()
        print("Bus properly shut down.")


if __name__ == "__main__":
    main()