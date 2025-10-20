# Importing Libraries
import serial #To connect to the Arduino serial port
import time

arduino = serial.Serial(port='/dev/ttyACM0', baudrate=9600, timeout=.1) #Serial port data

#Write from and read to Arduino 
def write_read(x):
    x = str(x) #Convert opCode to string
    arduino.write(bytes(x, 'utf-8')) #Write to serial
    data = ""
    if x == "3" or x == "5" or x == "6": #3 for temperature 6 for water level
        time.sleep(3) #Wait to give time for Arduino to process the data
        try:
            data = arduino.readline() #Read the Arduino's response
            data = int(data) #Convert data to int
            if x == "3": #If temperature data
                data = data / 10.0 #Convert from 10 int to float
                
        #If Failed to read response from Arduino
        except: 
            print("Too slow") #For referrence
            return "--.-" #Return Failue string
        
    return str(data) #Return the requested data

#If testser is run independently run an I/O in the command line
if __name__ == "__main__":
    while True:
        num = input("Enter a number: ") # Taking input from user
        value = write_read(num)
        print(value) # printing the value
