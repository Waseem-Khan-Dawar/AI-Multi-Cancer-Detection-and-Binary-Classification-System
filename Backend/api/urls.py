from django.urls import path
from .views import PredictBreastCancerView, PrdictLungCancerView, PublicCancerDetectionView

urlpatterns = [
    path('breast-model/', PredictBreastCancerView.as_view(), name='predict_breast_cancer'),  # URL for the prediction endpoint
    path('lung-model/', PrdictLungCancerView.as_view(), name='predict_lung_cancer'),  # URL for the prediction endpoint
    path('public-detect/', PublicCancerDetectionView.as_view(), name='public_cancer_detection'),  # Public cancer detection endpoint
]
