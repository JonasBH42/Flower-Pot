package com.example.flowerpot;

import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.appcompat.app.AppCompatActivity;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Bundle;
import android.view.View;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.Socket;
import java.net.UnknownHostException;


public class MainActivity extends AppCompatActivity {


    final int HEADER = 10; //Fixed length header for sending and receiving message length
    final int PORT_PHONE = 5781; //Phone's port
    final String DISCONNECT_MESSAGE = "!x"; //Message for disconnecting
    String SERVER = "45.79.150.181"; //Server's IP address
    Socket client0; //TCP socket object
    volatile boolean cliReady = false; //delay receiving until socket is connected
    TextView tempView; //Temperature readout
    TextView wlView; //Water level status readout
    TextView imResult; //Imaging data result
    ImageView plantPic; //Image from pot
    ActivityResultLauncher<Intent> arl; //Launches password activity and returns the password
    boolean isSending = false; //Is sendBytes in middle of sending



    @Override
    protected void onCreate(Bundle savedInstanceState)
    {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        //Assign widgets
         tempView = findViewById(R.id.temperature);
         wlView = findViewById(R.id.water_level);
         plantPic = findViewById(R.id.plant_image);
         imResult = findViewById(R.id.image_data);

         //Initialize password(second) activity launcher
         arl = registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), result -> {
             if (result.getResultCode() == Activity.RESULT_OK) //If password returns successfully
             {
                 assert result.getData() != null;
                 String passWord = result.getData().getStringExtra("result1"); //Retrieve extra named "result1"
                 try {
                     sendBytes(passWord); //Send password to server
                 } catch (IOException e) {
                     e.printStackTrace();
                 }
             }
         });

        ClientThread serverThread = new ClientThread(); //Create a thread for running the socket
        new Thread(serverThread).start(); //Run the thread
        
        new Thread(new RecThread()).start(); //Run the receive function on a new thread

    }

    //Sends message to server
    public void sendBytes(String message) throws IOException
    {
        OutputStream ops = client0.getOutputStream(); //Create instance of output stream
        //Create a data output stream from the output stream so we can send data through it
        DataOutputStream dataOutputStream = new DataOutputStream(ops); //Make a data output stream
        //Create the header with the length of the message length padded to complete header length
        StringBuilder space = new StringBuilder();
        for(int j = 0; j < HEADER - (Integer.toString(message.length()).length()); ++j)
            space.append(" ");
        String lmM = message.length() + space.toString() + message; //lm is the header
        byte[] bytesLmM = lmM.getBytes(); //Convert lm to byte array
        dataOutputStream.write(bytesLmM); //Send header to stream
        dataOutputStream.flush(); //Flush the stream to server
    }

    //Handles the pump button controls
    @SuppressLint("NonConstantResourceId")
    public void pump(View view) throws IOException
    {
        switch (view.getId()) //Set to auto on or off with respective opCodes using sendBytes
        {
            case R.id.pump_auto:
                sendBytes("10");
                break;
            case R.id.pump_on:
                sendBytes("11");
                break;
            case R.id.pump_off:
                sendBytes("12");
                break;
        }
    }

    //Handles the light button controls
    @SuppressLint("NonConstantResourceId")
    public void light(View view) throws IOException
    {
        switch (view.getId()) //Set to auto on or off with respective opCodes using sendBytes or request imaging data
        {
            case R.id.light_auto:
                sendBytes("20");
                break;
            case R.id.light_on:
                sendBytes("21");
                break;
            case R.id.light_off:
                sendBytes("22");
                break;

            case R.id.imaging:
                sendBytes("5");
                break;
        }
    }

    //Sends a request for an image of the pot with opCode 4 using sendBytes
    public void snapPic(View view)
    {
        try {
            sendBytes("4");
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    //Creates the TCP socket to the server on a separate thread
    class ClientThread implements Runnable {

        @Override
        public void run()
        {
            try {
                InetAddress serverAdd = InetAddress.getByName(SERVER); //Converts the server's IP address to an InetAddress

                client0 = new Socket(serverAdd, PORT_PHONE); //Create and connect the socket object to connect to the server's IP on the assigned port
                cliReady = true; //Allow receive function to start

            } catch (UnknownHostException e1) {
                e1.printStackTrace();
            } catch (IOException e1) {
                e1.printStackTrace();
            }
        }
    }

    //Runs the receive function on a separate thread
    class RecThread implements Runnable
    {
        @Override
        public void run()
        {
            while (true)
                receiveData();
        }

    }


        //Waits for a message from the server
        public void receiveData()
        {
                    while (!cliReady) //Waits for the server to connect
                    {

                    }
                    //Create and assign InputStream and DataInputStream for receiving data
                    InputStream ips = null;
                    DataInputStream dips = null;
                    try {
                        ips = client0.getInputStream();
                        dips = new DataInputStream(ips);
                    } catch (IOException e) {
                        e.printStackTrace();
                    }
                    byte[] byteLengthOfMessage = new byte[HEADER]; //byte array to receive header
                    String stringLengthOfMessage; //String to store the decoded header
                    try {
                        assert ips != null;
                        dips.read(byteLengthOfMessage,0,HEADER); //Receive header as bytes
                        stringLengthOfMessage = new String(byteLengthOfMessage); //Convert byte array header to String
                        int lom = convertHeaderToInt(stringLengthOfMessage); //Convert String header to int
                        byte[] bmg = new byte[lom]; //byte array to receive actual message
                        if(lom > 0)
                                dips.readFully(bmg,0,lom); //Store the message in byte array. Wait for entire message

                        String mg = null; //String to store decoded message

                        char dataCode = (char) bmg[0]; //Save the first char as dataCode which is the opCode

                        //If the data is not an image covert it to a String
                        if (dataCode != '4')
                            mg = new String(bmg);

                        //Run the correct function corresponding the opCode
                        switch (dataCode)
                        {
                            case '0':
                                //Run the password activity
                                Intent authenticator = new Intent(MainActivity.this,Auth.class);
                                arl.launch(authenticator);
                                break;


                            case '3':
                                //Receiving temperature data
                                sText(mg.substring(1),'3'); //Run sText to display received data to correct textview using the corresponding opCode
                                break;

                            case '4':
                                //Receive Image
                                Bitmap plantMap = BitmapFactory.decodeByteArray(bmg,1,bmg.length - 1); //Create bitmap image and copy received byte array into it
                                sImage(plantMap); //Run sImage to display the image
                                break;

                            case '5':
                                //Imaging data
                                sText(mg.substring(1),'5'); //Run sText to display received data to correct textview using the corresponding opCode
                                break;

                            case '6':
                                //Receiving water level sensor
                                sText(mg.substring(1),'6'); //Run sText to display received data to correct textview using the corresponding opCode
                                break;

                            default:
                                //Make toast with error message
                                sText(mg,'-'); //Run sText to display received data to correct textview using the corresponding opCode
                                break;

                        }

                    } catch (IOException e) {
                        e.printStackTrace();
                    }

        }

    //Receives a String and opCode and sets the string to the corresponding TextView
    @SuppressLint("SetTextI18n")
    public void sText(String message, char opCode)
    {
        //Must run on Main Thread
        runOnUiThread(() -> {
            switch (opCode)
            {
                case '3':
                    //Sets Temperature TextView
                    tempView.setText("Temperature: " + message);
                    break;

                case '5':
                    //Writes out Imaging result
                    imResult.setText(message);
                    break;

                case '6':
                    //Sets water level TextView
                    wlView.setText("Water Level: " + message);
                    break;

                default:
                    //If an unknown opCode is received make a Toast
                    Toast.makeText(getApplicationContext(),"Error with received data " + message, Toast.LENGTH_LONG).show();
                    break;
            }
        });
    }

    //Takes padded header as String, and returns the message length
    public int convertHeaderToInt(String Header)
    {
        for(int i = 0; i < Header.length() - 1; ++i)
        {
            if( Header.charAt(i) == ' ') //Runs until it gets to a space char
            {
                if(i == 0) //if length 0
                    return 0;

                return Integer.parseInt(Header.substring(0,i)); //After ascertaining the number segment of the header, convert it to an int and return it

            }
        }
        return Integer.parseInt(Header); //If there are no spaces then the entire header is the message length
    }

    //Saves the input bitmap image to the assigned ImageView
    public void sImage(Bitmap picMap)
    {
        //Must run on Main Thread
        runOnUiThread(() -> plantPic.setImageBitmap(picMap));
    }

    //When app closes send the Disconnect Message
    @Override
    protected void onDestroy()
    {
        try {
            sendBytes(DISCONNECT_MESSAGE); //Send the Disconnect Message
        } catch (IOException e) {
            e.printStackTrace();
        }
        super.onDestroy();
        getDelegate().onDestroy();
    }
}



