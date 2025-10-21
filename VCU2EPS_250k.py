import can
import time
import threading
SES_CRTl=[[0x169],
          [0,0,0,0],
          ['SES_crtlMode','SES_Crtl_Enable','SES_Target_Str_Angle','SES_Mode_switch'],
          [1,1,0.1,1],
          [0,0,-3000,0],
          [0,2,16,32],
          [1,0,2,1]] #motolola

SES_Err=[[0x202],
          [0]*11,
          ['SES_crtlMode','SES_Crtl_Enable','SES_Target_Str_Angle','SES_Mode_switch'],
          [1,1,1,1,1,1,1,1,1,1,1],
          [0]*11,
          [0,1,2,3,4,5,6,7,8,9,48,56],
          [1,0,0,0,0,0,0,0,0,1,1,1]] #motolola

SES_STATE=[[0x201],
          [0]*7,
          ['SES_crtlMode','SES_Crtl_Enable','SES_Target_Str_Angle','SES_Mode_switch'],
          [1,1,0.1,0.1,1,1,1],
          [0,0,-3000,-12.8,0,0,0,],
          [0,2,16,32,48,52,56],
          [1,0,2,1,1,0,1]] #motolola

SES = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
VCU = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)

def ses_ctrl_code(data):
    candata=[0]*8
    candata[0]=(int(data[0])&0xff) | ((int(data[1])<<2)&0xff)
    x=data[2]/SES_CRTl[3][2]-SES_CRTl[4][2]
    candata[1]=((int(x)>>8)&0xff)
    candata[2] = ((int(x)) & 0xff)
    candata[4]=int(data[3])
    msg = can.Message(
        arbitration_id=0x169,
        data=candata,
        is_extended_id=False
    )
    SES.send(msg)
def ses_crtl_decode(candata):
    data=[0]*4
    data[0]=candata[0]&0x01
    data[1]=(candata[0]>>2)&0x03
    data[2]=((candata[1]&0xff)<<8)+(candata[2]&0xff)
    data[2]=(data[2]+SES_CRTl[4][2])*SES_CRTl[3][2]

    data[3]=candata[4]&0x03
    return data

def ses_err_code(data):
    candata=[0]*8
    for i in range(8):
        candata[0]=(data[i]<<i)|candata[0]
    candata[1]=data[8]
    candata[6]=data[9]%16
    candata[7]=candata[0] ^ candata[1] ^ candata[2] ^ candata[3] ^ \
                         candata[4] ^ candata[5] ^ candata[6]
    msg = can.Message(
        arbitration_id=0x202,
        data=candata,
        is_extended_id=False
    )
    SES.send(msg)

def ses_err_decode(candata):
    data=[0]*11
    for i in range(8):
        data[i]=(candata[0]>>i)&0x01
    data[8]=candata[1]
    data[9]=candata[6]
    return  data

def ses_state_code(data):
    candata=[0]*8
    candata[0]=data[0]| (data[1]<<2)
    x=(data[2]-SES_STATE[4][2])/SES_STATE[3][2]
    candata[1]=(int(x)>>8&0xff)
    candata[2]=(int(x)&0xff)
    x=(data[3]-SES_STATE[4][3])/SES_STATE[3][3]
    candata[4]=int(x)&0xff
    candata[6]=(data[4]%16)&0xff | data[5]<<4
    for i in range(6):
        candata[7]=candata[7]+candata[i]
    candata[7]=candata[7]&0xff
    msg = can.Message(
        arbitration_id=SES_STATE[0][0],
        data=candata,
        is_extended_id=False
    )
    SES.send(msg)

def ses_state_decode(candata):
    data=[0]*6
    data[0]=candata[0]&0x01
    data[1]=candata[0]>>2&0x03
    data[2]=(candata[1]<<8&0xff00)|(candata[2]&0xff)
    data[2]=data[2]*SES_STATE[3][2]+SES_STATE[4][2]
    data[3]=candata[4]*SES_STATE[3][3]+SES_STATE[4][3]
    data[4]=candata[6]&0x0f
    data[5]=(candata[6]>>4)&0x03
    return data


def ses_main():
    t=0
    while True:
        ses_ctrl_code([1,3,100,3])
        ses_err_code([1,0,1,0,1,0,1,0,1,t])
        ses_state_code([1,3,-20,0,t,3])
        t+=1
        time.sleep(1)


def vcu_main():
    while True:
        for msg in VCU:
            if msg.arbitration_id==0x169:
                print("ID:0x169:",ses_crtl_decode(msg.data))
            elif msg.arbitration_id==0x202:
                print("ID:0x202:",ses_err_decode(msg.data))
            elif msg.arbitration_id==0x201:
                print("ID:0x201:",ses_state_decode(msg.data))





def main():
    """主程式入口."""
    sender_thread = threading.Thread(target=ses_main, daemon=True)
    receiver_thread = threading.Thread(target=vcu_main, daemon=True)
    sender_thread.start()
    receiver_thread.start()

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Stopping all nodes...")
    finally:
        VCU.shutdown()
        print("Bus properly shut down.")


if __name__ == "__main__":
    main()