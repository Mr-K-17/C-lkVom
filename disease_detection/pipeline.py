"""
pipeline.py – Three-stage detection pipeline for detect-v2.

Stage 1: quality gate  (quality.py)
Stage 2: optional gate model (skipped if GATE_MODEL_FILE absent)
Stage 3: existing ResNet call via predict_disease() + fusion (fusion.py)

Returns a dict with keys:
  status      : 'ok' | 'retake' | 'error'
  http_status : int (200 | 503)
  payload     : dict  (the result or error body)
"""
import os
from django.conf import settings
from . import quality
from . import fusion
from .views import predict_disease   # do NOT modify predict_disease

MODEL_FILE      = getattr(settings, 'MODEL_FILE',      settings.BASE_DIR / 'ml_model' / 'silkworm_model.pth')
GATE_MODEL_FILE = getattr(settings, 'GATE_MODEL_FILE', settings.BASE_DIR / 'ml_model' / 'gate_model.pth')

_503_MSG = {
    'en': 'Disease detection model is temporarily unavailable. Please try again later.',
    'kn': 'ರೋಗ ಪತ್ತೆ ಮಾಡ್ಲ್ ತಾತ್ಕಾಲಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
    'hi': 'रोग जाँच मॉडल अस्थायी रूप से अनुपलब्ध है। कृपया बाद में पुनः प्रयास करें।',
}

_RETAKE_MSG = {
    'en': 'Please retake the photo — the image is too blurry, dark, or small.',
    'kn': 'ದಯವಿಟ್ಟು ಫೋಟೋ ಮತ್ತೆ ತೆಗೆಯಿರಿ — ಚಿತ್ರ ತುಂಬಾ ಮಸುಕು, ಕತ್ತಲೆ ಅಥವಾ ಚಿಕ್ಕದಾಗಿದೆ.',
    'hi': 'कृपया फ़ोटो फिर से लें — छवि बहुत धुंधली, अंधेरी या छोटी है।',
}


def run(image_path: str, lang: str = 'en', symptoms: list = None) -> dict:
    """
    Returns:
      {'status': 'ok'|'retake'|'error', 'http_status': int, 'payload': dict}
    """
    lang = lang if lang in ('en', 'kn', 'hi') else 'en'

    # --- Stage 1: Quality gate ---
    q = quality.assess(image_path)
    if q['status'] == 'retake':
        return {
            'status': 'retake',
            'http_status': 200,
            'payload': {
                'status': 'retake',
                'message': _RETAKE_MSG[lang],
                'reasons': q['reasons'],
                'quality_score': q['score'],
            }
        }

    # --- Stage 2: Optional silkworm gate model (skip if file absent) ---
    gate_path = str(GATE_MODEL_FILE)
    if os.path.isfile(gate_path):
        try:
            _result = _run_gate(gate_path, image_path)
            if not _result.get('is_silkworm', True):
                return {
                    'status': 'retake',
                    'http_status': 200,
                    'payload': {
                        'status': 'retake',
                        'message': {
                            'en': 'No silkworm detected in the image. Please upload a silkworm photo.',
                            'kn': 'ಚಿತ್ರದಲ್ಲಿ ರೇಷ್ಮೆ ಹುಳು ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ರೇಷ್ಮೆ ಹುಳದ ಫೋಟೋ ಅಪ್ಲೋಡ್ ಮಾಡಿ.',
                            'hi': 'छवि में कोई रेशमकीट नहीं मिला। कृपया रेशमकीट की फ़ोटो अपलोड करें।',
                        }[lang],
                        'reasons': ['Not a silkworm image'],
                        'quality_score': q['score'],
                    }
                }
        except Exception:
            pass   # gate model failure is non-fatal; proceed to stage 3

    # --- Stage 3: Main ResNet model ---
    model_path = str(MODEL_FILE)
    if not os.path.isfile(model_path):
        return {
            'status': 'error',
            'http_status': 503,
            'payload': {
                'error': 'model_unavailable',
                'message': _503_MSG[lang],
                'message_en': _503_MSG['en'],
                'message_kn': _503_MSG['kn'],
                'message_hi': _503_MSG['hi'],
            }
        }

    try:
        result = predict_disease(image_path)
        if result.get('disease') == 'unknown':
            # predict_disease itself caught an exception (likely torch load failure)
            return {
                'status': 'error',
                'http_status': 503,
                'payload': {
                    'error': 'model_unavailable',
                    'message': _503_MSG[lang],
                    'message_en': _503_MSG['en'],
                    'message_kn': _503_MSG['kn'],
                    'message_hi': _503_MSG['hi'],
                }
            }
        result['quality_score'] = q['score']
        result['lang'] = lang

        # If diseased: compute fusion (possible disease, score, alternatives, precautions)
        if result.get('disease') == 'diseased':
            diseased_prob = result.get('all_predictions', {}).get('diseased', result.get('confidence', 80.0))
            fusion_data = fusion.compute_fusion(diseased_prob=diseased_prob, symptoms=symptoms or [], lang=lang)
            result.update({
                'possible_disease': fusion_data['possible_disease'],
                'score': fusion_data['score'],
                'alternatives': fusion_data['alternatives'],
                'precautions': fusion_data['precautions'],
                'general_precautions': fusion_data['general_precautions'],
                'disclaimer': fusion_data['disclaimer'],
            })

        return {'status': 'ok', 'http_status': 200, 'payload': result}
    except Exception as exc:
        return {
            'status': 'error',
            'http_status': 503,
            'payload': {
                'error': 'model_unavailable',
                'message': _503_MSG[lang],
                'message_en': _503_MSG['en'],
                'message_kn': _503_MSG['kn'],
                'message_hi': _503_MSG['hi'],
                'detail': str(exc),
            }
        }


def _run_gate(gate_path: str, image_path: str) -> dict:
    """Stub for gate model — replace when gate model is trained."""
    return {'is_silkworm': True, 'score': 1.0}
