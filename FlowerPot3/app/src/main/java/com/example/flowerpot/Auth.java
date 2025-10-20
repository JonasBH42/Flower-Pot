package com.example.flowerpot;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import androidx.appcompat.app.AppCompatActivity;



public class Auth extends AppCompatActivity {
    EditText pwd; //EditText for typing password
    Button submitPwd; //Button to send the password


    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.authentication);

        //Assign the widgets
        pwd = findViewById(R.id.editTextTextPassword);
        submitPwd = findViewById(R.id.send_pass);
    }

    //Function is executed when submit button is pressed. Sends password
    public void sendPwd(View view)
    {
        String pass = String.valueOf(pwd.getText()); //Save password from pwd to String

        //Create an Intent to send the password back to the main activity
        Intent resultIntent = new Intent();
        resultIntent.putExtra("result1", pass); //Save the password to extra named "result1"
        setResult(RESULT_OK, resultIntent);
        finish();
    }

}
