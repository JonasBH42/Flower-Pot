import testser #Connects to the Arduino
import socket #To create a TCP socket
import time
import threading
import camera_pot #Runs the Raspberry pi camera
import get_health_data #Runs the Machine Learning analysis


HEADER = 10 #Fixed size to send the message length
PORT_POT = 5782 #The port to connect to on the server
FORMAT = 'utf-8' #What format to encode the messages from
DISCONNECT_MESSAGE = "!x" #Message to shut down 
SERVER = "45.79.150.181" #Server's IP address
ADDR = (SERVER, PORT_POT) #Tuple for Server address

WL_THRESH = 400 #Threshold for water level status
sendtmp = False

pot = socket.socket(socket.AF_INET, socket.SOCK_STREAM) #Create TCP socket
pot.connect(ADDR) #Connect to server

isavail = True #To prevent trouble if disconnected

isrun = False #Prevent another thread from trying to connect to arduino while one is running

tms = time.time() #Start time for temperature counter
tms2 = time.time() #Start time for water level counter

def temptime(tms,tms2):
    global isrun #Same isrun for all threads
    
    while True:
        tmnow = time.time() #Get time to see if enough time elapsed to send another temperature / water level 
        while isrun: #If another thread is running wait
            pass
        isrun = True #Block other threads
        
        if tmnow - tms >= 10: #If 10 seconds elapsed
            print("temptime!") #For referrence
            tms = time.time() #Reset counter
            tosend2 = testser.write_read('3') #opCode 3 to get temperature from Arduino
            if tosend2 != "--.-": #If the connection didn't fail
                send("3",tosend2) #Send data to server
                print(tosend2) #For referrence     
        isrun = False #Allow other threads to access the Arduino
        
        while isrun: #If another thread is running wait
            pass
        
        isrun = True #Block other threads
        
        #water level sensor
        if tmnow - tms2 >= 45: #If 45 seconds elapsed
            print("water level time") #For referrence
            tms2 = time.time() #Reset counter
            tosendlevel = testser.write_read('6') #opCode 6 to get water level sensor data from Arduino
            if tosendlevel != "--.-": #If the connection didn't fail
                if tosendlevel == "0" or tosendlevel == "0.00": #If completely empty
                    send("6","Empty!") #Send data to server
                    print(tosendlevel) #For referrence
        
                else:
                    try:
                        tosendlevel = int(tosendlevel)  #Convert data from Arduino to int
                        if tosendlevel < WL_THRESH: #If level is lower than set threshold
                            send("6","Low!") #Send data to server
                            print(tosendlevel) #For referrence

                        elif tosendlevel >= WL_THRESH: #If level is higher than or equal to set threshold
                            send("6","OK") #Send data to server
                            print(tosendlevel) #For referrence
                            
                            
                    except:
                        print("Bad water level sensor data")#For referrence
                        
        isrun = False #Allow other threads to access the Arduino

#Sends data to server
def send(datacode,msg,filetype = "data"): #opCode, message, is msg data or an image
    if isavail:
        if filetype == "image": #if msg is an image
            message = msg #Don't encode it, since it is already bytes
        else:
            message = msg.encode(FORMAT) #Encode the message to bytes
        
        datacode = datacode.encode(FORMAT) #Encode the opCode to bytes
        message = b''.join([datacode,message]) #Prefix the message with the opCode
        msg_length = len(message) #Get the message length
        send_length = str(msg_length) #Convert it to a string
        send_length += ' ' * (HEADER - len(send_length)) #Pad the length to header size
        send_length = send_length.encode(FORMAT) #Encode the header to bytes
        print(send_length) #For referrence
        pot.send(send_length) #Send header to server
        
        
        if msg_length > 0:
            pot.send(message) #Send message to server
       
#Receive a message from the server
def receive():
    msg_length = pot.recv(HEADER).decode(FORMAT) #Receive the message header
    msg = None
    if msg_length: #If msg_length is not Empty
        msg_length = int(msg_length) #Convert it to int
        msg = pot.recv(msg_length).decode(FORMAT) #Receive actual message
    return msg #Return the message

#Shut down socket
def disconnect():
    send(DISCONNECT_MESSAGE) #Tell the server that pot is shutting down
    pot.close() #Close the socket connection

#Run a new thread to handle the temperature and water level
tempthread = threading.Thread(target = temptime,args = (tms,tms2))
tempthread.start()


#Handle the data received
while True:
    
    action = receive() #Wait until server sends data
    
    while isrun: #If another thread is running wait
        pass
    isrun = True #Block other threads
    
    if action: #If message is non empty
        
        #Send an image to sever, opCode 4
        if action == "4" or action == 4:
            pic_location = camera_pot.takepic() #Take a picture
            binpicreader = open(pic_location,"rb") #Open picture file
            binpic = binpicreader.read() #Read the picture to memory
            send("4",binpic,"image") #Send image to server
            binpicreader.close() #Close the picture file
        
        #Compute machine learning analysis and send the result to the server, Opcode 5
        elif action == "5" or action == 5:
            plant_health = get_health_data.compute_health(camera_pot.takepic()) #Take a picture and run the regression analysis
            send("5",plant_health) #Send result to server
            
            
        #Run the code given into the arduino controller (to control the light and pump)
        print("Received", action) #For referrence
        tosend = testser.write_read(action)
            
    isrun = False #Allow other threads to access the Arduino
    
#If loop is terminated diconnect from server
disconnect()