import can
import time
import threading
bus = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
VCU = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)

dbs_feed_back_date=[[0x142],
          [0,3,2,3,0.1,5,11,1,1,0,0],
          ['error','park_error','workmode','brakeACK','MCpress','pedalopeing','ref_iq','pedalflag','estop','rollcounter','checksum'],
          [1,1,1,1,0.1,1,0.5,1,1,1,1],
          [0,0,0,0,0,0,-20,0,0,0,0],
          [0,6,8,16,24,32,40,48,49,52,56],
            [1,0,1,1,1,1,1,1,0,0,1]]
dbs_fault_coddehub=[[0x143],
                    [16384,16,0,6553.5,0],
                    ['Faultcode','waringcode','actualpress','angle','checksum'],
                    [1,1,0.1,0.1,1],
                    [0,0,0,0,0],
                    [0,24,32,40,56],
                    [3,1,1,2,1]]
vcu_DBS_CMD=[[0x154],
             [0,0,1.1],
             ['DBS_valid','VCU_DBS_workmode','VCU_DBS_HP_Pressure'],
             [1,1,0.1],
             [0,0,0],
             [0,8,16],
             [1,1,1]]


def vcu_DBS_CMD_decode(candata):
    global vcu_DBS_CMD,VCU
    data=[0,0,0]
    cansit=0
    for i in range(len(vcu_DBS_CMD[2])):
        for j in range(vcu_DBS_CMD[6][i]):
            data[i]=data[i]+(candata[cansit]<<(8*(vcu_DBS_CMD[6][i]-j-1)))
            cansit+=1
        data[i]=(data[i]*vcu_DBS_CMD[3][i])+vcu_DBS_CMD[4][i]
    #print(data)

def dbs_fault_coddehub_decode(candata):
    global dbs_fault_coddehub,VCU
    data= [0, 0, 0, 0, 0]
    cansit=0
    for i in range(len(dbs_fault_coddehub[2])):
        for j in range(dbs_fault_coddehub[6][i]):
            data[i]=data[i]+(candata[cansit]<<(8*(dbs_fault_coddehub[6][i]-j-1)))
            cansit+=1
        data[i]=(data[i]*dbs_fault_coddehub[3][i])+dbs_fault_coddehub[4][i]
    #print(data)

def dbs_feed_back_decode(candata):
    #print(candata)
    global dbs_fault_coddehub,VCU
    data= [0,0,0,0,0,0,0,0,0,0,0]
    cansit=0
    for i in range(len(dbs_feed_back_date[2])):
        for j in range(dbs_feed_back_date[6][i]):
            data[i]=data[i]+(candata[cansit]<<(8*(dbs_feed_back_date[6][i]-j-1)))
            cansit+=1
        data[i]=((data[i]+dbs_feed_back_date[4][i])*dbs_feed_back_date[3][i])
        if i==1:
            data[1]=(data[0]>>6)&3
            data[0]=data[0]&3
        if i==9:
            A=data[7]
            data[7] = A & 1
            data[8] = (A >> 1 ) & 1
            data[9] = (A >> 4)& 0xf

    print('uncode',data)




def vcu_DBS_CMD_code():
    global vcu_DBS_CMD,VCU
    data=[0,0,0]
    candata=[0, 0, 0, 0, 0, 0, 0, 0]
    for i in range(len(vcu_DBS_CMD[1])):
        data[i]=vcu_DBS_CMD[1][i]/vcu_DBS_CMD[3][i]-vcu_DBS_CMD[4][i]

        for j in range(vcu_DBS_CMD[6][i]):
            candata[(vcu_DBS_CMD[5][i] // 8) + j] = int(int(data[i]) >> (8 * j) & 0xff)
    msg = can.Message(arbitration_id=vcu_DBS_CMD[0][0],
                      data=candata,
                      is_extended_id=False)
    VCU.send(msg)

def dbs_fault_coddehub_code():
    global dbs_fault_coddehub
    global bus
    data = [0, 0, 0, 0, 0]
    candata = [0, 0, 0, 0, 0, 0, 0, 0]
    for i in range(len(dbs_fault_coddehub[1])):
        data[i]=dbs_fault_coddehub[1][i]/dbs_fault_coddehub[3][i]-dbs_fault_coddehub[4][i]
        for j in range(dbs_fault_coddehub[6][i]):
            candata[(dbs_fault_coddehub[5][i] // 8)+j]=int(  int(data[i])>>(8*j)& 0xff   )
        if (dbs_fault_coddehub[5][i] // 8 == 7):
            candata[7] = candata[0] ^ candata[1] ^ candata[2] ^ candata[3] ^ candata[4] ^ candata[5] ^ candata[6]
    msg = can.Message(arbitration_id=0x143,
                      data=candata,
                      is_extended_id=False)
    bus.send(msg)
    #print(msg)
def dbs_feed_back_code(time):
    global dbs_feed_back_date
    global bus
    data=[0,0,0,0,0,0,0,0,0,0,0]
    candata=[0,0,0,0,0,0,0,0]
    for i in range(len(dbs_feed_back_date[1])):
        data[i]=dbs_feed_back_date[1][i]/dbs_feed_back_date[3][i]-dbs_feed_back_date[4][i]
        candata[dbs_feed_back_date[5][i]//8]=int((int(data[i])<<(dbs_feed_back_date[5][i]%8))+candata[dbs_feed_back_date[5][i]//8])

        if dbs_feed_back_date[5][i]==52:
           # print(candata[6])
            candata[6]=candata[6]+((time%15)<<4)
            #print(candata[6])
        if dbs_feed_back_date[5][i]//8==7:
            candata[7]=candata[0]^candata[1]^candata[2]^candata[3]^candata[4]^candata[5]^candata[6]
    #print(candata)
    msg = can.Message(arbitration_id=0x142,
                     data=candata,
                     is_extended_id=False)
    bus.send(msg)
    #print(msg)

def DBS_main():
    global bus,VCU
    t=0
    while True :
        t+=1
        dbs_feed_back_code(t)
        dbs_fault_coddehub_code()
        vcu_DBS_CMD_code()
        #dbs_feed_back_date[1][4]+=0.3
        if dbs_feed_back_date[1][4]>25.6:
            dbs_feed_back_date[1][4]=0
        print('code',dbs_feed_back_date[1])
        time.sleep(0.01)

def receiver():
    rc = can.interface.Bus(bustype='virtual', channel='vcan0', bitrate=500000)
    #print('goof')
    while True:
        for msg in rc:
           if msg.arbitration_id==0x154:
               vcu_DBS_CMD_decode(msg.data)
           if msg.arbitration_id == 0x143:
               dbs_fault_coddehub_decode(msg.data)
           if msg.arbitration_id == 0x142:
               dbs_feed_back_decode(msg.data)


# 建立執行緒
t_sender = threading.Thread(target=DBS_main, daemon=True)
t_receiver = threading.Thread(target=receiver, daemon=True)

# 啟動執行緒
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

