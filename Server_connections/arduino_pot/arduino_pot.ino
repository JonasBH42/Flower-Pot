//Soil sensor and pump
#define SoilPin A0 //To receive soil moisture level
#define Motor 8 //For water pump power
int toWater = 0; //Count of sensor data below threshold
float soilValue = 0; //Soil moisture level
int pump_start_time = 0; //Pump start time
int pump_stop_time_q = 0; //Current time
int PUMP_DURATION = 3000; //When pump runs it should run for 3 seconds
bool watering = false; //Is the pump on by on mode

//light sensor and light
#define LightPin A1 //To receive brightness level
#define Light 7 //For LED power
float limo = 0.0; //Light level

//Thermometer
#define Tempin A2 //To receive temperature data
double tem = 0; //Temperature
int tems;

//water level
#define LevelPin A3 //To receive water level data
double water_level = 0; //Water level

//serial
int data=0; //Input data 
short c_pump = 0; //Is pump commanded on
short c_light = 0; //Is light commanded on

void setup() 
{
 pinMode(Motor,OUTPUT); //Set pump pin to output mode
 pinMode(Light,OUTPUT); //Set light pin to output mode
 Serial.begin(9600); //serial baudrate
} 
void loop()
{ 
 
  //Ambient temperature
  tem = analogRead(Tempin);
  //Convert sensor data to actual temerature
  tem *= 5.0/1024;
  tem = (tem-0.5)*100;
 //Multiply by 10 to turn the flaot into an int for sending over serial
  tems = 10*tem; 
  //Serial.println(tem);

  //water level
  water_level = analogRead(LevelPin);
  //Serial.println(water_level);
  
 //receive serial command
 if(Serial.available())
 {
 data = Serial.readString().toInt();
 //Serial.println(data);
 }
 switch(data)
 {
  // 1x for pump, 2x for light, 3 is temperature, 5 is for brightness level, 6 is water level. For x: 0 is auto, 1 is on, 2 is off.
  
  case 10:
  c_pump = 0;
  break;
  
  case 11:
  c_pump = 1;
  break;

  case 12:
  c_pump = 2;
  break;
  
  case 20:
  c_light = 0;
  break;

  case 21:
  c_light = 1;
  break;
  
  case 22:
  c_light = 2;
  break;

  case 3:
  Serial.println(tems);
  break;

  case 5:
  Serial.println((int)analogRead(LightPin));
  break;
  
  case 6:
  Serial.println((int)water_level);
  break;

  default:
  break;
 }
 
 data = 0; //Reset data

 
 
 //Soil moisture
 soilValue = analogRead(SoilPin);
 //Serial.println(soilValue);

//Pump logic
 if(c_pump == 0) //If pump on auto mode
 {
   if(watering)
   {
     digitalWrite(Motor,LOW);
     watering = false;
   }
   if(soilValue<600) //If soil too dry
   {
    toWater++; //Add to the 'too low' count
    if(toWater>=200) //If 'too low' 200 times
    {
      digitalWrite(Motor,HIGH); //Activate pump
      pump_start_time = millis(); //Get time to count seconds
      toWater = 0; //Reset counter
    }
    pump_stop_time_q = millis(); //Gets current time
    //Checks if the pump ran for alloted time
    if(abs(pump_stop_time_q - pump_start_time) > PUMP_DURATION)
    {
      digitalWrite(Motor,LOW); //Shut off the pump
      pump_start_time = pump_stop_time_q; //Set the start time to finish time
    }

    
   }
 }
  //Set pump to on
  if(c_pump == 1)
  {
    digitalWrite(Motor,HIGH);
    watering = true;
  }

  //Set pump to off
  if(c_pump == 2)
  {
    digitalWrite(Motor,LOW);
    watering = false;
  }
  
  //Light sensor
  limo = analogRead(LightPin);
  //Serial.println(limo);
  
  //If light is on on, or is on auto and light level is too low
  if(c_light == 1 || (limo<150 && c_light != 2))
  {
    digitalWrite(Light,HIGH); //Turn light on
  
  }
  
  //If light is on off, or is on auto and light level crosses minimum threshold
  if(c_light == 2 || (limo>200 && c_light != 1))
  {
   
    digitalWrite(Light,LOW); //Turn light off
  }

  //Pause for 30 ms
  delay(30);
  
 }
