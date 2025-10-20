import run_prediction_data #Actually runs the regression
import testser #To comunicate with the Arduino

BRIGHT_ENOUGH = 200 #Brightness decider threshold

#Receives an image path and returns the analysis result
def compute_health(im):
    light_lvl = "_" #Brightness level
    
    #Catch any error in analysis
    try:
        #Catch any error in Arduino communication
        try:
            while light_lvl == "_" or light_lvl == "--.-": #If connection fails repeat the request
                light_lvl = testser.write_read("5") #Get brightness level
            light_lvl = int(light_lvl) #Convert the result into int
            print(light_lvl) #For referrence
        
        #If Connection with srduino fails
        except:
            print("Arduino fail") #For referrence
        
        #If the brightness is sufficient
        if light_lvl > BRIGHT_ENOUGH:
            result = run_prediction_data.return_prediction(im) #Run the analysis on the given image
            print(result) #For referrence
            
            #If the regression returns a positive result
            if result == ['0']:
                return "Plant is healthy according to the analysis"
            
            #If the regression returns a negative result
            else:
                return "Plant is not in optimal health according to the analysis"
            
        #If it's too dark
        else:
            return "Too dark to get an accurate image"
    
    #If there is any exception in the analysis
    except:
        print("Analysis failed")
    
    #Either way reset the light level
    finally:
        light_lvl = "_"
        
#If get_health_data is run independently run an I/O in the command line
if __name__ == "__main__":
    while True:
        a = input("Enter an image path: ") #Get image filepath from user
        print(compute_health(a)) #Run the evaluation function and print result