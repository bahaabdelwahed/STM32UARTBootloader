import serial
import os 
import time 
from simple_term_menu import TerminalMenu

def main():
    options = ["Configuration","GET_INFO","Dump_Flash","Write_Flash",'earase',"exit"]
    t = TerminalMenu(options,title="STM32 - Make Sure You are in SystemMemory Mode")
    index = t.show()
    selected= options[index]
    return selected
commands = {
    "get_command": 0x00,
    "get_version_command": 0x01,
    "get_id_command": 0x02,
    "read_memory_command": 0x11,
    "go_command": 0x21,
    "write_memory_command": 0x31,
    "extended_erase_command": 0x44,
    "special_command": 0x50,
    "write_protect_command": 0x63,
    "write_command": 0x73,
}
os.environ["UART_C"] = "/dev/ttyACM0-115200-8-E-1"
dev = "/dev/ttyACM0"
bauderate = 115200
def connect():
 cg = os.environ.get('UART_C')
 cc = cg.split('-')[0]
 if not os.path.exists(cc):
     return 0
 print("STM32 UART TOOLKIT\r\n-------------------------------\r\n")
 ser = serial.Serial(cg.split('-')[0],int(cg.split('-')[1]), bytesize=serial.EIGHTBITS,parity=serial.PARITY_EVEN,stopbits=serial.STOPBITS_ONE, timeout=1)
 time.sleep(2)
 val = 0x7F
 #byte = val.to_bytes(1, byteorder='big')
 ser.write(serial.to_bytes([0x7F]))
 rsp = ser.readline().rstrip()
 print("result =0x{}".format(rsp.hex()))
 return ser
ser = connect()
if ser == 0 :
    print("NO DEVICE DETECTED")
    exit(1)
def get_info():
    ro=[]
    msg = "sending"
    for i in range(0,4):
        print(msg)
        msg+='.'
        time.sleep(0.5)
    print("\r\n")
    ser.write(serial.to_bytes([0x00,0xFF]))
    time.sleep(0.3) 
    rss = ser.read(100)
    #print("result = {}".format(rss.hex()))
    rss= "".join(rss.hex())
    for i in range(0,len(rss),2):
        ro.append("0x{}".format(rss[i:i+2]))
    #print(ro)
    for val in ro:
        #val = "0x{}".format(val)
        for v ,k in commands.items():
            val = int(val,16)
            val = hex(val)
            if val == hex(k):
                print("{} => {}".format(v,hex(k)))

def config():
    cg= os.environ.get('UART_C')
    device = cg.split('-')[0]
    bauderate = cg.split('-')[1]
    databit = cg.split('-')[2]
    options = ["A - Device : "+device,"B - bauderate : " +bauderate,"C - Date Bit : "+databit]
    menu = TerminalMenu(options)
    selected_index = menu.show()
    selected = options[selected_index]
    lettre = selected[0]
    if lettre == "B":
      bauderate= input ("Value : ")
      #bb = "/dev/ttyACM0-{}-8-E-1".format(bd)
    elif lettre == "A":
      device= input("Value : ")
    elif lettre == "C":
      databit = input("Value :")
    bb = "{}-{}-{}-E-1".format(device,bauderate,databit)
    return bb

def c(hex_value):
    # Convert hex to integer
    int_value = int(hex_value, 16)
    complement_value = ~int_value & 0xFFFF
    
    return hex(complement_value)
bar = [0x08,0x00,0x00,0x00,0x08]
val = 0x08003FFF
val2=0


byte_1=0
byte_2=0
byte_3=0
def xor(a,b,c,d):
    a = int(a,16)
    b = int (b,16)
    c = int(c,16)
    d = int(d,16)
    r = a^b^c^d
    return hex(r)


def dump():
  
 ser.write(serial.to_bytes([0x11,0xEE]))
 time.sleep(0.3)
 rs = ser.read(100)
 print("ReSPONSE TO 0x11EE is 0x{}".format(rs))
 #--------
 print("this will dump only 4 sectors")
 sectors = [0x08000000,0x08003FFF,0x08007FFF,0x0800BFFF,0x0800FFFF,0x0801FFFF]
 for i in range(0,len(sectors)-2):
  for address in range(sectors[i],sectors[i+1]+1,0xFE):
    #address = address + i
    byte_0 = (address >> 24) & 0xFF  # Most significant byte
    byte_1 = (address >> 16) & 0xFF
    byte_2 = (address >> 8) & 0xFF
    byte_3 = address & 0xFF
    a = f"0x{byte_0:02X}"
    b = f"0x{byte_1:02X}"
    c = f"0x{byte_2:02X}"
    d = f"0x{byte_3:02X}"
    ch = xor(a,b,c,d)
    ch ="{}".format(ch)
    ch = int(ch,16)
    #bb = [a,hex(b),hex(c),hex(d),f"0x{ch:02X}"]
    bar = [byte_0,byte_1,byte_2,byte_3,ch]
    print(bar)
    print("-------------Read Sector {} 16Kbyte From 0x{}----------------".format(i,hex(address)))
    ser.write(serial.to_bytes(bar))
    time.sleep(0.3)
    ser.write(serial.to_bytes([0xFE,0x01])) 
    time.sleep(1)
    rs = ser.read(255)
    print(rs)
    print("**************************************")
    ser.write(serial.to_bytes([0x11,0xEE]))
    time.sleep(0.3)
    rs = ser.read(100)
    
def flash(address,Data):
 ser.write(serial.to_bytes([0x31,0xCE]))
 time.sleep(0.3)
 rs = ser.read(100)
 #address = 0x08000000
 print("ReSPONSE TO 0x31CE is 0x{}".format(rs))
 #ser.write(serial.to_bytes([0x31,0xCE]))
 #time.sleep(0.3)
 #rs = ser.read(100)
 byte_0 = (address >> 24) & 0xFF  # Most significant byte
 byte_1 = (address >> 16) & 0xFF
 byte_2 = (address >> 8) & 0xFF
 byte_3 = address & 0xFF
 a = f"0x{byte_0:02X}"
 b = f"0x{byte_1:02X}"
 c = f"0x{byte_2:02X}"
 d = f"0x{byte_3:02X}"
 ch = xor(a,b,c,d)
 ch ="{}".format(ch)
 ch = int(ch,16)
 print("{} {} {} {} {} ".format(a,b,c,d,hex(ch)))
 #bb = [a,hex(b),hex(c),hex(d),f"0x{ch:02X}"]
 bob = [byte_0,byte_1,byte_2,byte_3,ch] 
 print(bob)
 time.sleep(1)
 ser.write(serial.to_bytes(bob))
 time.sleep(1)
 rs = ser.read(10)
 print("ADRESS = {}".format(rs))
 longeur = (len(Data)-1) & 0xFF
 print(longeur)
 ser.write(serial.to_bytes([longeur]))
 time.sleep(0.3)
 rs = ser.read(100)
 print("Longeur = {}".format(rs))
 checksum = 0
 for d in Data:
  
  checksum = checksum ^int(d,16)
  ser.write(serial.to_bytes([int(d,16)])) 
  #time.sleep(0.2)

 checksum = checksum ^ longeur
 print(checksum)
 ser.write(serial.to_bytes([checksum])) 
 rs = ser.read(100)
 print("RS = {}".format(rs))
 #-------
def extended():
     ser.write(serial.to_bytes([0x44,0xBB]))
     rs = ser.read(100)
     ser.write(serial.to_bytes([0x00,0x04,0x00,0x00,0x00,0x01,0x00,0x02,0x00,0x04,0x00,0x05,0x06]))
     print("RS = {}".format(rs))

def write_flash():
    address=0x08000000
    offset = 0
    file = input("File Binaire : ")
    with open(file,"rb") as file:
         by = file.read()
    data= [f'0x{byte:02x}' for byte in by]
    leng = len(data)
    print(data[offset:offset+20])
    while leng > 256:
     flash(address,data[offset:offset+256])
     offset = offset +256
     print("write {} byte in 0x{}".format(offset,hex(address)))
     address = address +256
     leng = leng - 256
while(True):
 selected = main()
 print("selec = {}".format(selected))
 if selected=="GET_INFO":
    get_info()
 elif selected=="Configuration":
    os.environ["UART_C"] = config()
    ser = connect()
    if ser == 0:
        print("No Device Detected")
        exit(1)
 elif selected=="exit":
    break
 elif selected== "Dump_Flash":
    dump()
 elif selected=="Write_Flash":
    write_flash()
 elif selected == "earase":
     extended()
 main()
