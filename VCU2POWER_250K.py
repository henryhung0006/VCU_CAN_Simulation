import can
import time
import threading

table = [
    0x00, 0x1D, 0x3A, 0x27, 0x74, 0x69, 0x4E, 0x53, 0xE8, 0xF5, 0xD2, 0xCF, 0x9C, 0x81, 0xA6, 0xBB,
    0xCD, 0xD0, 0xF7, 0xEA, 0xB9, 0xA4, 0x83, 0x9E, 0x25, 0x38, 0x1F, 0x02, 0x51, 0x4C, 0x6B, 0x76,
    0x87, 0x9A, 0xBD, 0xA0, 0xF3, 0xEE, 0xC9, 0xD4, 0x6F, 0x72, 0x55, 0x48, 0x1B, 0x06, 0x21, 0x3C,
    0x4A, 0x57, 0x70, 0x6D, 0x3E, 0x23, 0x04, 0x19, 0xA2, 0xBF, 0x98, 0x85, 0xD6, 0xCB, 0xEC, 0xF1,
    0x13, 0x0E, 0x29, 0x34, 0x67, 0x7A, 0x5D, 0x40, 0xFB, 0xE6, 0xC1, 0xDC, 0x8F, 0x92, 0xB5, 0xA8,
    0xDE, 0xC3, 0xE4, 0xF9, 0xAA, 0xB7, 0x90, 0x8D, 0x36, 0x2B, 0x0C, 0x11, 0x42, 0x5F, 0x78, 0x65,
    0x94, 0x89, 0xAE, 0xB3, 0xE0, 0xFD, 0xDA, 0xC7, 0x7C, 0x61, 0x46, 0x5B, 0x08, 0x15, 0x32, 0x2F,
    0x59, 0x44, 0x63, 0x7E, 0x2D, 0x30, 0x17, 0x0A, 0xB1, 0xAC, 0x8B, 0x96, 0xC5, 0xD8, 0xFF, 0xE2,
    0x26, 0x3B, 0x1C, 0x01, 0x52, 0x4F, 0x68, 0x75, 0xCE, 0xD3, 0xF4, 0xE9, 0xBA, 0xA7, 0x80, 0x9D,
    0xEB, 0xF6, 0xD1, 0xCC, 0x9F, 0x82, 0xA5, 0xB8, 0x03, 0x1E, 0x39, 0x24, 0x77, 0x6A, 0x4D, 0x50,
    0xA1, 0xBC, 0x9B, 0x86, 0xD5, 0xC8, 0xEF, 0xF2, 0x49, 0x54, 0x73, 0x6E, 0x3D, 0x20, 0x07, 0x1A,
    0x6C, 0x71, 0x56, 0x4B, 0x18, 0x05, 0x22, 0x3F, 0x84, 0x99, 0xBE, 0xA3, 0xF0, 0xED, 0xCA, 0xD7,
    0x35, 0x28, 0x0F, 0x12, 0x41, 0x5C, 0x7B, 0x66, 0xDD, 0xC0, 0xE7, 0xFA, 0xA9, 0xB4, 0x93, 0x8E,
    0xF8, 0xE5, 0xC2, 0xDF, 0x8C, 0x91, 0xB6, 0xAB, 0x10, 0x0D, 0x2A, 0x37, 0x64, 0x79, 0x5E, 0x43,
    0xB2, 0xAF, 0x88, 0x95, 0xC6, 0xDB, 0xFC, 0xE1, 0x5A, 0x47, 0x60, 0x7D, 0x2E, 0x33, 0x14, 0x09,
    0x7F, 0x62, 0x45, 0x58, 0x0B, 0x16, 0x31, 0x2C, 0x97, 0x8A, 0xAD, 0xB0, 0xE3, 0xFE, 0xD9, 0xC4
]


MOTOR = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=250000)
VCU = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=250000)
BMS = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=250000)
MOTOR_FEEDBAK=[[0x18101EF3],
               [0]*12,
               [1,1,1,1,1,1,1,1,1,1,1,1],
               [0,0,0,0,0,0,0,-40,-40,0,0,0],
               [0,1,3,5,7,8,19,32,40,48,52,56],
               [1,2,2,2,1,11,13,8,8,2,4,8],'intel']

MOTOR_FEEDBAK2=[[0x18F890F3],
               [0]*11,
               [1,1,1,1,1,1,1,0.1,100,1,0.1],
               [0,0,0,0,0,0,0,-1000,0,0,0],
               [0,2,3,4,5,7,8,16,32,40,48],
               [2,1,1,1,2,1,8,16,8,8,16],'intel']

MOTOR_FEEDBAK3=[[0x18F891F3],
               [0]*4,
               [1,0.1,0.1,1],
               [0,-2000,0,0],
               [0,16,32,48],
               [8,16,16,16],'intel']

AUTO_MOTOR_CMD=[[0x1410F31E],
               [0]*13,
               [1,1,1,1,1,1,0.4,5,5,1,100,1,1],
               [0]*13,
               [0,1,2,3,5,7,8,16,24,32,45,52,56],
               [1,1,1,2,2,1,8,8,8,13,7,4,8],'intel']

BMS_ALARM=[[0x18F815F3],
               [0]*16,
               [1]*16,
               [0]*16,
               [0,2,4,6,8,10,12,14,16,18,20,22,24,26,32,40],
               [2,2,2,2,2,2,2,2,2,2,2,2,2,2,8,8],'intel']

BMS_STATUS=[[0x18F810F3],
               [0]*5,
               [0.1,0.1,1,1],
               [0,-800,0,0,0],
               [0,16,32,40,48],
               [16,16,8,8,8],'intel']

BMS_TIME=[[0x18F880F3],
               [0]*5,
               [1]*5,
               [0]*5,
               [0,16,24,32,40],
               [16,8,8,8,8],'intel']

def crc_calculate(data, length):
    # 初始 CRC
    crc = 0x00

    # 遍历 data 中的字节
    for i in range(length):
        c = data[i]
        crc = table[crc ^ c]  # 查表，代替了模2除法

    # 最后异或
    crc ^= 0x00
    return crc




def motor_feedback1_code (data):
    candata=[0]*8
    for i in range(12):
        data[i]=int((data[i]-MOTOR_FEEDBAK[3][i])/MOTOR_FEEDBAK[2][i])
    candata[0]=data[0]&0X01 |(data[1]&0X03<<1) |(data[2]&0X03<<3) |(data[3]&0X03<<5) |(data[4]&0X01<<7)
    candata[1]=data[5]&0xff
    candata[2]=(data[5]>>8 | data[6]<<3)&0xff
    candata[3]=(data[6]>>5)&0xff
    candata[4]=data[7]&0xff
    candata[5]=data[8]&0xff
    candata[6]=data[9]&0x03 | (data[10]%15)<<4 & 0xf0
    candata[7]=crc_calculate(candata,7)
    msg = can.Message(
        arbitration_id=MOTOR_FEEDBAK[0][0],
        data=candata,
        is_extended_id=True
    )
    MOTOR.send(msg)

def motor_feedback1_decode(candata):
    data=[0]*12
    data[0]=candata[0]&0x01
    data[1] = (candata[0]>>1) & 0x03
    data[2] = (candata[0] >> 3) & 0x03
    data[3] = (candata[0] >> 5) & 0x03
    data[4] = (candata[0] >> 7) & 0x01
    data[5]=(candata[1]&0xff)|((candata[2]&0x07)<<8)
    data[6]=(candata[3]&0xff)<<5|((candata[2]&0xF8)>>3)
    data[7]=candata[4]
    data[8]=candata[5]
    data[9]=candata[6]&0x03
    data[10]=candata[6]>>4&0xf0
    data[11]=candata[7]
    for i in range(12):
        data[i]=data[i]*MOTOR_FEEDBAK[2][i]+MOTOR_FEEDBAK[3][i]
    return data

def motor_feedback2_code(data):
    candata=[0]*8
    for i in range(11):
        data[i]=int((data[i]-MOTOR_FEEDBAK2[3][i])/MOTOR_FEEDBAK2[2][i])
    candata[0]=data[0]&0x03 | data[1]&0x01<<2 | data[2]&0x01<<3  | data[3]&0x01<<4 | data[4]&0x03<<5  | data[5]&0x01<<7
    candata[1]=data[6]&0xff
    candata[2]=data[7]&0xff
    candata[3]=data[7]>>8&0xff
    candata[4]=data[8]&0xff
    candata[5]=data[9]&0xff
    candata[6]=data[10]&0xff
    candata[7]=data[10]>>8&0xff
    msg = can.Message(
        arbitration_id=MOTOR_FEEDBAK2[0][0],
        data=candata,
        is_extended_id=True
    )
    MOTOR.send(msg)

def motor_feedback2_decode(candata):
    data=[0]*11
    data[0]=candata[0]&0x03
    data[1] = candata[0] >> 2 & 0x01
    data[2] = candata[0] >> 3 & 0x01
    data[3] = candata[0] >> 4 & 0x01
    data[4] = candata[0] >> 5 & 0x03
    data[5] = candata[0] >> 7 & 0x01
    data[6] = candata[1] & 0xff
    data[7] = candata[2] & 0xff |candata[3] & 0xff << 8
    data[8] = candata[4] & 0xff
    data[9] = candata[5] & 0xff
    data[10] =  candata[6] & 0xff |candata[7] & 0xff <<8
    for i in  range(11):
        data[i]=data[i]*MOTOR_FEEDBAK2[2][i]+MOTOR_FEEDBAK2[3][i]
    return data

def motor_feedback3_code(data):
    candata=[0]*8
    for i in range(4):
        data[i] = int((data[i] - MOTOR_FEEDBAK3[3][i]) / MOTOR_FEEDBAK3[2][i])
    candata[0] = data[0] & 0xff
    candata[2] = data[1] & 0xff
    candata[3] = data[1] >> 8 & 0xff
    candata[4] = data[2] & 0xff
    candata[5] = data[2] >> 8 & 0xff
    candata[6] = data[3] & 0xff
    candata[7] = data[3] >> 8 & 0xff
    msg = can.Message(
        arbitration_id=MOTOR_FEEDBAK3[0][0],
        data=candata,
        is_extended_id=True
    )
    MOTOR.send(msg)

def motor_feedback3_decode(candata):
    data=[0]*4
    data[0] = candata[0] & 0xff
    data[1] = candata[2] & 0xff | candata[3] & 0xff << 8
    data[2] = candata[4] & 0xff | candata[5] & 0xff << 8
    data[3] = candata[6] & 0xff | candata[7] & 0xff << 8
    for i in  range(4):
        data[i]=data[i]*MOTOR_FEEDBAK3[2][i]+MOTOR_FEEDBAK3[3][i]
    return  data

def auto_motor_cmd_code(data):
    candata=[0]*8
    for i in range(13):
        data[i] = int((data[i] - AUTO_MOTOR_CMD[3][i]) / AUTO_MOTOR_CMD[2][i])
    candata[0] = data[0] & 0x01 | data[1] & 0x01 <<1 | data[2] & 0x01 << 0x01 | data[3] & 0x03 <<3 | data[4] & 0x03 & 0x03 | data[5] & 0x01 <<7
    candata[1] = data[6] & 0xff
    candata[2] = data[7] & 0xff
    candata[3] = data[8] & 0xff
    candata[4] = data[9] & 0xff
    candata[5] = data[9] >>8 & 0xff | data[10] <<5 & 0xe0
    candata[6] = data[10] >>3 & 0x0f | (data[11]%16)<<4
    candata[7] = crc_calculate(candata, 7)
    msg = can.Message(
        arbitration_id=AUTO_MOTOR_CMD[0][0],
        data=candata,
        is_extended_id=True
    )
    VCU.send(msg)

def auto_motor_cmd_decode(candata):
    data=[0]*13
    data[0] = candata[0] & 0x01
    data[1] = candata[0] >> 1 & 0x01
    data[2] = candata[0] >> 2 & 0x01
    data[3] = candata[0] >> 3 & 0x03
    data[4] = candata[0] >> 5 & 0x03
    data[5] = candata[0] >> 7 & 0x01
    data[6] = candata[1] & 0xff
    data[7] = candata[2] & 0xff
    data[8] = candata[3] & 0xff
    data[9] = candata[4] & 0xff | candata[5] & 0x1f << 8
    data[10] = candata[5] >> 5 & 0x07 | candata[6] & 0x0f << 3
    data[11] = candata[6] >> 4 & 0x0f
    data[12] = candata[7] & 0xff
    for i in range(13):
        data[i] = data[i] * AUTO_MOTOR_CMD[2][i] + AUTO_MOTOR_CMD[3][i]
    return data

def bms_alarm_code(data):
    candata=[0]*8
    for i in range(13):
        data[i] = int((data[i] - BMS_ALARM[3][i]) / BMS_ALARM[2][i])
    candata[0] = data[0] & 0x03 | data[1] & 0x03 << 2 | data[2] & 0x03 << 4 | data[3] & 0x03 << 6
    candata[1] = data[4] & 0x03 | data[5] & 0x03 << 2 | data[6] & 0x03 << 4 | data[7] & 0x03 << 6
    candata[2] = data[8] & 0x03 | data[9] & 0x03 << 2 | data[10] & 0x03 << 4 | data[11] & 0x03 << 6
    candata[3] = data[12] & 0x03 | data[13] & 0x03 << 2
    candata[4] = data[14] & 0xff
    candata[5] = data[15] & 0xff
    msg = can.Message(
        arbitration_id = BMS_ALARM[0][0],
        data = candata,
        is_extended_id = True
    )
    BMS.send(msg)

def bms_alarm_decode(candata):
    data=[0]*16
    for i in range(3):
        data[4 * i + 0] = candata[i] & 0x03
        data[4 * i + 1] = candata[i] >> 2 & 0x03
        data[4 * i + 2] = candata[i] >> 4 & 0x03
        data[4 * i + 3] = candata[i] >> 6 & 0x03
    data[12] = candata[3] & 0x03
    data[13] = candata[3] >> 2 & 0x03
    data[14] = candata[4] & 0xff
    data[15] = candata[6] & 0xff
    for i in range(13):
        data[i] = data[i] * BMS_ALARM[2][i] + BMS_ALARM[3][i]
    return data

def bms_status_code(data):
    candata=[0]*8
    for i in range(5):
        data[i] = int((data[i] - BMS_STATUS[3][i]) / BMS_STATUS[2][i])
    candata[0] = data[0] & 0xff
    candata[1] = data[0] >> 8 & 0xff
    candata[2] = data[1] & 0xff
    candata[3] = data[1] >> 8 & 0xff
    candata[4] = data[2] & 0xff
    candata[5] = data[3] & 0xff
    candata[6] = data[4] & 0xff
    msg = can.Message(
        arbitration_id = BMS_STATUS[0][0],
        data = candata,
        is_extended_id = True
    )
    BMS.send(msg)
def bms_status_deccode(candata):
    data=[0]*5
    data[0] = (candata[1] & 0xff << 8) | (candata[0] & 0xff)
    data[1] = (candata[3] & 0xff << 8) | (candata[2] & 0xff)
    data[2] = candata[4] & 0xff
    data[3] = candata[5] & 0xff
    data[4] = candata[6] & 0xff
    for i in range(5):
        data[i] = data[i] * BMS_STATUS[2][i] + BMS_STATUS[3][i]
    return data

def bms_time_code(data):
    candata=[0]*8
    for i in range(5):
        data[i] = int((data[i] - BMS_TIME[3][i]) / BMS_TIME[2][i])
    candata[0] = data[0] & 0xff
    candata[1] = data[0] >> 8 & 0xff
    candata[2] = data[1] & 0xff
    candata[3] = data[2] & 0xff
    candata[4] = data[3] & 0xff
    candata[5] = data[4] & 0xff
    msg = can.Message(
        arbitration_id = BMS_TIME[0][0],
        data = candata,
        is_extended_id = True
    )
    BMS.send(msg)

def bms_time_decode(candata):
    data=[0]*5
    data[0] = (candata[1] & 0xff << 8) | (candata[0] & 0xff)
    data[1] = candata[2] & 0xff
    data[2] = candata[3] & 0xff
    data[3] = candata[4] & 0xff
    data[4] = candata[5] & 0xff
    for i in range(5):
        data[i] = data[i] * BMS_TIME[2][i] + BMS_TIME[3][i]
    return data