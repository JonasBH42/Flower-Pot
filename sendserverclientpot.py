import socket 
import threading
import sys

HEADER = 10 #Fixed header length for sending message size

PASSWORD = "1228" #Default password

#Set first argument value to password if exists
try:
    PASSWORD = str(sys.argv[1])
except:
    print("argument error")

#Configure the port for the user
PORT_PHONE = 5781
SERVER = '' #To set as localhost
ADDR_PHONE = (SERVER, PORT_PHONE)

#Configure the port for the pot
PORT_POT = 5782
ADDR_POT = (SERVER, PORT_POT)

FORMAT = 'utf-8' #Set format
DISCONNECT_MESSAGE = "!x" #To shut down the connection

#Nested list to store the data for transfer from pot to phone and vice versa index 0 for phone, and index 1 for pot
phone_or_pot = [[],[]]

#Create the TCP sockets and bind them to their respective addresses
server_phone = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_phone.bind(ADDR_PHONE)

server_pot = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_pot.bind(ADDR_POT)

#This function will run for both the phone and the pot 
def handle_client(conn, addr,ph_or_po): #conn is the socket object, addr is the ip-port tuple, ph_or_po is the identifier 0 for phone 1 for pot
    print(f"[NEW CONNECTION] {addr} connected.")
    global phone_or_pot
    is_recv_running = False #in order to ensure that the port is constantly awaiting messages it will run a new receive thread if completed the receive function 
    connected = True #To break the while loop if disconnected

    #send from server to client
    def send(source,msg):
        #send the message length in a fixed size header, and then send the actual message
        message = msg
        msg_length = len(message)
        send_length = str(msg_length).encode(FORMAT)
        send_length += b' ' * (HEADER - len(send_length))
        source.send(send_length)
        source.send(message)

    #receive from client and store it in the proper place in the nested list phone_or_pot
    def receive(source,is_pw): #is_pw to check if the message is a password or not; "pw" for password, anything else for not
        global phone_or_pot
        nonlocal is_recv_running
        nonlocal connected
        msg_length = source.recv(HEADER).decode(FORMAT) #first receive the size from a fixed size header
       
       #receive message into msg
        msg = ''
        if msg_length:
            print(msg_length)
            #Verify that the message length is a valid number
            try:
                msg_length = int(msg_length)
            except:
                print("Error in receiving data")
                is_recv_running = False #Allow a new receive thread to be created
                return None #Return that it failed
            msg = source.recv(msg_length,socket.MSG_WAITALL)
            

        if msg:
            
            #Make sure the message is a not a password
            if not is_pw == "pw":
                phone_or_pot[ph_or_po].append(msg) #Append the message to be sent to the other client
            
            #Check if it is a disconnect message
            if msg == (DISCONNECT_MESSAGE.encode(FORMAT)):
                print("disconnected from ",ph_or_po)
                connected = False
            
            is_recv_running = False #Allow a new receive thread to be created
            
            #If it is a password return the password decoded
            if is_pw == "pw":
                return msg.decode(FORMAT)

    #Demand a password if it is a phone connecting           
    if ph_or_po == 0:
        connected = False
        send(conn,"0".encode(FORMAT)) #Send code 0 to phone to tell it to send the password

        for t in range(3): #Allow 3 tries before shutting the connection
            try:
                pw = receive(conn,"pw")
                if pw == None: #If there is a problem with the header of the received message
                    t -= 1 #Allow another try
                    continue #Run the password request again

                if pw == PASSWORD: #if correct password entered
                    connected = True
                    print("Permission Granted!")
                    break
                send(conn,"0".encode(FORMAT)) #Ask for password again
            except:
                print("Connection issues")

        #If wrong password or other issues, send disconnect messsage to phone
        if not connected:
            send(conn,DISCONNECT_MESSAGE.encode(FORMAT))

    #Loops as long as connected
    while connected:
        
        #If there is an unsent message so send it to other client
        if phone_or_pot[1-ph_or_po]: 
            
            for x,ms in enumerate(phone_or_pot[1-ph_or_po]):
                try:
                    send(conn,ms)
                
                #If connection fails clear out the list
                except:
                    phone_or_pot[1-ph_or_po] = []
                    connected = False
                    print("disconnected")
                    break
                #Delete message from list
                del phone_or_pot[1-ph_or_po][x]

        #Initiate  a new receive Thread
        if not is_recv_running:
            is_recv_running = True
            recv_thread = threading.Thread(target=receive, args=(conn,' '))
            recv_thread.start()
    
    #End this completed receive thread by closing the connection
    conn.close()
        
#Waits and sets up connections
def start():
    server_phone.listen(1)
    server_pot.listen(1)
    print(f"[LISTENING] Server is listening on {SERVER}")
    
    #Connect to pot
    conn_po, addr_po = server_pot.accept()
    thread_po = threading.Thread(target=handle_client, args=(conn_po, addr_po,1))
    thread_po.start()
    print("Connected to pot")

    #Waits for phone to connect and loops for repeated connections
    while True:
        conn_ph, addr_ph = server_phone.accept()
        thread_ph = threading.Thread(target=handle_client, args=(conn_ph, addr_ph,0))
        thread_ph.start()
        print("Connected to phone")

print("[STARTING] server is starting...")
start()
