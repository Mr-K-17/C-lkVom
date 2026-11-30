from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .models import DiseaseReport
from .serializers import DiseaseReportSerializer
import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import json
import os

# ── Load model once when server starts ──────────────────
MODEL_PATH  = 'ml_model/silkworm_model.pth'
LABELS_PATH = 'ml_model/class_labels.json'

model_instance  = None
class_labels    = None

def load_model():
    global model_instance, class_labels
    if model_instance is None:
        import torch
        import torchvision.transforms as transforms
        from torchvision import models
        with open(LABELS_PATH, 'r') as f:
            class_labels = json.load(f)
        m = models.resnet18(weights=None)
        m.fc = torch.nn.Sequential(
    torch.nn.Linear(m.fc.in_features, 256),
    torch.nn.ReLU(),
    torch.nn.Dropout(0.6),
    torch.nn.Linear(256, 64),
    torch.nn.ReLU(),
    torch.nn.Dropout(0.4),
    torch.nn.Linear(64, 2)
)
        m.load_state_dict(torch.load(MODEL_PATH, map_location='cpu'))
        m.eval()
        model_instance = m
    return model_instance, class_labels

# ── Treatment Guide ──────────────────────────────────────
TREATMENT_GUIDE = {
    'healthy': {
        'status':           '✅ Healthy',
        'message':          'Your silkworm is healthy!',
        'treatment':        'Continue regular care. Maintain temperature 24-28°C and humidity 70-85%. Feed fresh mulberry leaves 3-4 times daily. Keep rearing trays clean.',
        'immediate_action': 'immediate_healthy', 
        'severity':         'none',
    },
    'diseased': {
        'status':           '⚠️ Disease Detected',
        'message':          'Disease symptoms detected in your silkworm!',
        'treatment':        'Immediately isolate the affected silkworms. Disinfect rearing equipment with bleach solution. Check for specific symptoms and consult sericulture officer.',
        'immediate_action': 'immediate_diseased',
        'severity': 'high',
    },
}


def predict_disease(image_path):
    try:
        mdl, labels = load_model()

        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                [0.485, 0.456, 0.406],
                [0.229, 0.224, 0.225]
            )
        ])

        img        = Image.open(image_path).convert('RGB')
        img_tensor = transform(img).unsqueeze(0)

        with torch.no_grad():
            outputs       = mdl(img_tensor)
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

        # Get probabilities for each class
        diseased_prob = round(float(probabilities[0].item()) * 100, 2)
        healthy_prob  = round(float(probabilities[1].item()) * 100, 2)

        # Determine disease based on highest probability
        if diseased_prob > healthy_prob:
            disease    = 'diseased'
            confidence = diseased_prob
        else:
            disease    = 'healthy'
            confidence = healthy_prob

        guide = TREATMENT_GUIDE.get(disease, TREATMENT_GUIDE['diseased'])

        return {
            'disease':          disease,
            'confidence':       confidence,
            'status':           guide['status'],
            'message':          guide['message'],
            'treatment':        guide['treatment'],
            'immediate_action': guide['immediate_action'],
            'severity':         guide['severity'],
            'all_predictions': {
                'diseased': diseased_prob,
                'healthy':  healthy_prob,
            }
        }

    except Exception as e:
        return {
            'disease':          'unknown',
            'confidence':       0.0,
            'status':           '❌ Error',
            'message':          'Prediction failed',
            'treatment':        'Please try again with a clearer image.',
            'immediate_action': '',
            'severity':         'unknown',
            'error':            str(e)
        }


class DiseaseDetectionView(APIView):
    permission_classes = (IsAuthenticated,)
    parser_classes     = (MultiPartParser, FormParser)

    def post(self, request):
        if 'image' not in request.FILES:
            return Response(
                {'error': 'Please upload an image'},
                status=status.HTTP_400_BAD_REQUEST
            )

        image_file = request.FILES['image']
        allowed    = ['image/jpeg', 'image/png', 'image/jpg']

        if image_file.content_type not in allowed:
            return Response(
                {'error': 'Only JPG and PNG images allowed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Save image and create report
        report = DiseaseReport(
            farmer               = request.user,
            image                = image_file,
            predicted_disease    = 'healthy',
            confidence_score     = 0.0,
            treatment_suggestion = ''
        )
        report.save()

        # Run ML prediction
        result = predict_disease(report.image.path)

        # Update report with results
        report.predicted_disease    = result['disease']
        report.confidence_score     = result['confidence']
        report.treatment_suggestion = result['treatment']
        report.save()

        return Response({
            'message': 'Disease detection complete!',
            'result': {
                'disease':          result['disease'],
                'status':           result['status'],
                'confidence':       f"{result['confidence']}%",
                'treatment':        result['treatment'],
                'immediate_action': result.get('immediate_action', ''),
                'severity':         result['severity'],
                'image_url':        request.build_absolute_uri(report.image.url),
                'report_id':        report.id,
                'timestamp':        report.created_at,
                'all_predictions':  result.get('all_predictions', {}),
            }
        }, status=status.HTTP_200_OK)


class DiseaseHistoryView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class   = DiseaseReportSerializer

    def get_queryset(self):
        return DiseaseReport.objects.filter(
            farmer=self.request.user
        ).order_by('-created_at')