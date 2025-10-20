from picamera import PiCamera

import time

#Take a picture and save it to Specified folder
def takepic():
        
    camera = PiCamera() #Create new PiCamera instance
    camera.resolution = (600,450) #Set resolution to save transmitted data
    picname = "/home/pi/Desktop/Server_connections/plant_images/" + str(int(time.time())) + ".bmp" #Create filename from time taken
    camera.capture(picname) #Take a picture and save it to the address stored in picname
    time.sleep(2)#Give the  camera 2 seconds to run
    camera.close() #Shut off the camera
    return picname #Return picture's path

#If run independantly
if __name__ == "__main__":
    takepic()

