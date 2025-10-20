#Import the evaluation modules
from tensorflow.keras.applications import VGG16
from tensorflow.keras.applications.vgg16 import preprocess_input
from tensorflow.keras.preprocessing.image import img_to_array
from tensorflow.keras.preprocessing.image import load_img

import numpy as np #For reshaping the image int a usable format
import pickle #For accessing our model

#Feature extraction model
model = VGG16(weights="imagenet", include_top=False)

#Open our model
f = open("model.cpickle", "rb") #Open the cpickle file
model_pickle = f.read() #Read the model
plant_model = pickle.loads(model_pickle) #Unpickle the model
f.close() #Close the file

#Takes an image and converts it into a feature vector
def convert_to_features(imagePath):
    
    # Load the input image using the Keras helper utility while ensuring the image is resized to 224x224 pixels
    image = load_img(imagePath, target_size=(224, 224))
    image = img_to_array(image)
    
    # preprocess the image by expanding the dimensions and subtracting the mean RGB pixel intensity from the ImageNet dataset
    image = np.expand_dims(image, axis=0)
    image = preprocess_input(image)
    batchImages = [image]
    batchImages = np.vstack(batchImages)
    features = model.predict(batchImages)
    features = features.reshape((features.shape[0], 7 * 7 * 512)) #Reshape the features to be used in the evaluation
    
    return features #Returns the feature vector

#Receives an image and returns our model's prediction
def return_prediction(imagePath):
    pf = convert_to_features(imagePath) #Converts the image int  a feature vector
    return plant_model.predict(pf) #Predicts using the feature vector and returns if it matches or not