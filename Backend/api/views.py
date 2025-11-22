from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
import os
from django.conf import settings
from tensorflow.keras.models import load_model
from PIL import Image
import numpy as np

# Loading ML Models using Absolute Path

# Loading Breast model only once globally
breast_model_path = os.path.join(settings.BASE_DIR, 'api', 'models', 'breast_model.h5')            
breast_model = load_model(breast_model_path)

# Loading Lung model only once globally
lung_model_path = os.path.join(settings.BASE_DIR, 'api', 'models', 'lung_model.h5')
lung_model = load_model(lung_model_path)

# Loading Colon model only once globally
colon_model_path = os.path.join(settings.BASE_DIR, 'api', 'models', 'colon_cnn_model.h5')
colon_model = load_model(colon_model_path)

class PublicCancerDetectionView(APIView):
    """
    Public cancer detection endpoint that accepts cancer type and image
    No authentication required
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        try:
            # Get cancer type and image from request
            cancer_type = request.data.get('cancer_type', '').lower()
            image_file = request.FILES.get('image')
            
            if not image_file:
                return Response({
                    'error': 'No image file provided',
                    'help': 'Please upload an image file'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if not cancer_type:
                return Response({
                    'error': 'Cancer type is required',
                    'help': 'Please specify cancer_type: breast, lung, or colon'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Validate cancer type
            valid_types = ['breast', 'lung', 'colon']
            if cancer_type not in valid_types:
                return Response({
                    'error': f'Invalid cancer type: {cancer_type}',
                    'help': f'Valid types are: {", ".join(valid_types)}'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Process image based on cancer type
            if cancer_type == 'breast':
                result = self._predict_breast_cancer(image_file)
            elif cancer_type == 'lung':
                result = self._predict_lung_cancer(image_file)
            elif cancer_type == 'colon':
                result = self._predict_colon_cancer(image_file)
            
            return Response(result)
            
        except Exception as e:
            return Response({
                'error': f'An error occurred during prediction: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _predict_breast_cancer(self, image_file):
        """Predict breast cancer using the breast model"""
        try:
            # Open and convert to RGB
            img = Image.open(image_file).convert('RGB')
            
            # Resize image to 50x50 as per model requirement
            img = img.resize((50, 50))
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Normalize pixel values
            img_array = img_array / 255.0
            
            # Expand dimensions to add batch size (1, 50, 50, 3)
            img_array = np.expand_dims(img_array, axis=0)
            
            # Model prediction
            prediction = breast_model.predict(img_array)
            confidence_score = prediction[0][0]
            
            # Determine result based on confidence score
            if confidence_score > 0.5:
                result = "Benign (Non-IDC)"
                is_malignant = False
            else:
                result = "Malignant (IDC)"
                is_malignant = True
            
            return {
                'cancer_type': 'breast',
                'result': result,
                'is_malignant': is_malignant,
                'confidence': round(confidence_score * 100, 2),
                'confidence_raw': float(confidence_score),
                'recommendations': self._get_breast_recommendations(is_malignant, confidence_score)
            }
            
        except Exception as e:
            raise Exception(f"Breast cancer prediction failed: {str(e)}")
    
    def _predict_lung_cancer(self, image_file):
        """Predict lung cancer using the lung model"""
        try:
            # Open and convert to RGB
            img = Image.open(image_file).convert('RGB')
            
            # Resize image to 128x128 as per model requirement
            img = img.resize((128, 128))
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Normalize pixel values
            img_array = img_array / 255.0
            
            # Expand dimensions to add batch size
            img_array = np.expand_dims(img_array, axis=0)
            
            # Model prediction
            prediction = lung_model.predict(img_array)
            confidence_score = prediction[0][0]
            
            # Determine result based on confidence score
            if confidence_score > 0.5:
                result = "Malignant (Lung Cancer Detected)"
                is_malignant = True
            else:
                result = "Benign (No Lung Cancer Detected)"
                is_malignant = False
            
            return {
                'cancer_type': 'lung',
                'result': result,
                'is_malignant': is_malignant,
                'confidence': round(confidence_score * 100, 2),
                'confidence_raw': float(confidence_score),
                'recommendations': self._get_lung_recommendations(is_malignant, confidence_score)
            }
            
        except Exception as e:
            raise Exception(f"Lung cancer prediction failed: {str(e)}")
    
    def _predict_colon_cancer(self, image_file):
        """Predict colon cancer using the colon model"""
        try:
            # Open and convert to RGB
            img = Image.open(image_file).convert('RGB')
            
            # Resize image to 128x128 as per model requirement (adjust if different)
            img = img.resize((128, 128))
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Normalize pixel values
            img_array = img_array / 255.0
            
            # Expand dimensions to add batch size
            img_array = np.expand_dims(img_array, axis=0)
            
            # Model prediction
            prediction = colon_model.predict(img_array)
            confidence_score = prediction[0][0]
            
            # Determine result based on confidence score
            if confidence_score > 0.5:
                result = "Malignant (Colon Cancer Detected)"
                is_malignant = True
            else:
                result = "Benign (No Colon Cancer Detected)"
                is_malignant = False
            
            return {
                'cancer_type': 'colon',
                'result': result,
                'is_malignant': is_malignant,
                'confidence': round(confidence_score * 100, 2),
                'confidence_raw': float(confidence_score),
                'recommendations': self._get_colon_recommendations(is_malignant, confidence_score)
            }
            
        except Exception as e:
            raise Exception(f"Colon cancer prediction failed: {str(e)}")
    
    def _get_breast_recommendations(self, is_malignant, confidence):
        """Get recommendations for breast cancer results"""
        if is_malignant:
            return [
                "Immediate consultation with an oncologist is recommended",
                "Schedule a biopsy for definitive diagnosis",
                "Consider additional imaging tests (MRI, ultrasound)",
                "Discuss treatment options with your healthcare team",
                "Regular follow-up appointments are essential"
            ]
        else:
            return [
                "Continue with regular breast cancer screening",
                "Maintain healthy lifestyle habits",
                "Schedule follow-up mammogram as recommended",
                "Be aware of any changes in breast tissue",
                "Consult your doctor if you notice any new symptoms"
            ]
    
    def _get_lung_recommendations(self, is_malignant, confidence):
        """Get recommendations for lung cancer results"""
        if is_malignant:
            return [
                "Immediate consultation with a pulmonologist or oncologist",
                "Schedule a biopsy for definitive diagnosis",
                "Consider CT scan or PET scan for staging",
                "Discuss treatment options with your healthcare team",
                "Quit smoking if applicable and avoid secondhand smoke"
            ]
        else:
            return [
                "Continue with regular health check-ups",
                "Maintain a smoke-free environment",
                "Exercise regularly to improve lung health",
                "Monitor for any respiratory symptoms",
                "Consult your doctor if you experience persistent cough or breathing issues"
            ]
    
    def _get_colon_recommendations(self, is_malignant, confidence):
        """Get recommendations for colon cancer results"""
        if is_malignant:
            return [
                "Immediate consultation with a gastroenterologist or oncologist",
                "Schedule a colonoscopy for definitive diagnosis",
                "Consider additional imaging tests (CT scan, MRI)",
                "Discuss treatment options with your healthcare team",
                "Maintain a healthy diet and lifestyle"
            ]
        else:
            return [
                "Continue with regular colon cancer screening",
                "Maintain a high-fiber diet",
                "Stay hydrated and exercise regularly",
                "Be aware of any changes in bowel habits",
                "Schedule follow-up colonoscopy as recommended"
            ]

class PredictBreastCancerView(APIView):
    # def get(self, request):
    #     # Render the form when user first visits
    #     return render(request, 'breast_upload_template.html')

    def post(self, request):
        file = request.FILES.get('image')

        if not file:
            return Response({'error': 'No file uploaded'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # --- Updated Model Prediction Logic ---

            # Open and convert to RGB (if not already)
            img = Image.open(file).convert('RGB')

            # Resize image to 50x50 as per model requirement
            img = img.resize((50, 50))

            # Convert to numpy array
            img_array = np.array(img)

            # Normalize pixel values
            img_array = img_array / 255.0

            # Expand dimensions to add batch size (1, 50, 50, 3)
            img_array = np.expand_dims(img_array, axis=0)

            # Model prediction
            breast_prediction = breast_model.predict(img_array)

            # breast_prediction = breast_model.predict(img_array)  # This should be the prediction line
            # Extract confidence score from the prediction
            # Assuming the model outputs a single value between 0 and 1 for binary classification
            # breast_confidence_score = breast_prediction[0][0]  # Adjust based on your model's output shape
            # For binary classification, the output is usually a single value between 0 and 1
            # If the value is greater than 0.5, classify as malignant (IDC), else benign (Non-IDC)
            # breast_confidence_score = breast_prediction[0][0]
            # Extract confidence score from the prediction
            
            breast_confidence_score = breast_prediction[0][0]

            if breast_confidence_score > 0.5:
                breast_result = "✅ Prediction: Benign (Non-IDC)"
            else:
                breast_result = "🛑 Prediction: Malignant (IDC)"


            # Pass both result and confidence to template
            return Response({
                'prediction': breast_result,
                'confidence': f"{breast_confidence_score:.6f}"  # rounding to 2 decimal places
            })

        except Exception as e:
            return render(request, 'upload.html', {'error': str(e)})


class PrdictLungCancerView(APIView):
    
    # def get(self, request):
    #     # Render the Lung Cancer From when user first visits
    #     return render(request, 'lung_cancer_upload_template.html')
    
    def post(self, request):
        file = request.FILES.get('image')
        
        if not file:
            return Response({'error': 'No file uploaded'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            img = Image.open(file).convert('RGB')
            img = img.resize((128, 128))
            img_array = np.array(img)
            img_array = img_array / 255.0   
            img_array = np.expand_dims(img_array, axis=0)
            
            lung_prediction = lung_model.predict(img_array)
            lung_confidence_score = lung_prediction[0][0]
            
            if lung_confidence_score > 0.5:
                lung_result = "🛑 Prediction: Malignant (Lung Cancer Detected.)"
            else:
                lung_result = "✅ Prediction: Benign (No Lung Cancer Detected.)"
                
            return Response({
                'prediction': lung_result,
                'confidence': f"{lung_confidence_score:.6f}"
            })
                
        except Exception as e:
            return render(request, 'lung_cancer_upload_template.html', {
                'error': f"An error occurred: {str(e)}"
            })