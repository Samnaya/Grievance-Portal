"""
AI Image Verification using Google Cloud Vision API.

To enable:
  1. pip install google-cloud-vision
  2. Set GOOGLE_VISION_API_KEY in settings.py (or use service account JSON)

Falls back gracefully to REVIEW status if API is unavailable or not configured.
"""
import base64
import json
import logging
import urllib.request
import urllib.error

from django.conf import settings

logger = logging.getLogger(__name__)

# Labels that strongly indicate a genuine civic complaint image
CIVIC_LABELS = {
    'road', 'pothole', 'street', 'pavement', 'asphalt', 'infrastructure',
    'water', 'pipe', 'sewage', 'drain', 'flood', 'leak', 'garbage',
    'waste', 'trash', 'debris', 'electricity', 'wire', 'cable', 'pole',
    'construction', 'building', 'wall', 'damage', 'crack', 'broken',
    'lamp', 'light', 'streetlight', 'mud', 'puddle', 'waterlogging',
    'rubble', 'pit', 'hole', 'ditch', 'repair', 'maintenance',
}

# Labels that suggest the image is NOT a civic complaint
REJECTION_LABELS = {
    'selfie', 'portrait', 'face', 'person standing', 'food', 'restaurant',
    'animal', 'pet', 'indoor', 'living room', 'bedroom', 'screenshot',
    'document', 'text', 'paper',
}


def analyse_image(image_file_path: str) -> dict:
    """
    Analyse an evidence image using Google Cloud Vision API.

    Returns:
        {
          'verdict':    'PASS' | 'REVIEW' | 'FAIL',
          'confidence': 0–100 (float),
          'reason':     str,
          'labels':     list[str],
        }
    """
    api_key = getattr(settings, 'GOOGLE_VISION_API_KEY', None)

    if not api_key:
        # No API key configured — mark for manual review
        logger.info("GOOGLE_VISION_API_KEY not set. Skipping AI analysis.")
        return {
            'verdict':    'REVIEW',
            'confidence': 0.0,
            'reason':     'AI analysis not configured. Requires manual review.',
            'labels':     [],
        }

    try:
        with open(image_file_path, 'rb') as f:
            image_b64 = base64.b64encode(f.read()).decode('utf-8')

        payload = json.dumps({
            "requests": [{
                "image": {"content": image_b64},
                "features": [
                    {"type": "LABEL_DETECTION",       "maxResults": 15},
                    {"type": "SAFE_SEARCH_DETECTION"},
                    {"type": "IMAGE_PROPERTIES"},
                ]
            }]
        }).encode('utf-8')

        url = f"https://vision.googleapis.com/v1/images:annotate?key={api_key}"
        req = urllib.request.Request(
            url, data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode('utf-8'))

        response = result.get('responses', [{}])[0]

        # ── Safe-search check ─────────────────────────────────
        safe = response.get('safeSearchAnnotation', {})
        unsafe_levels = {'LIKELY', 'VERY_LIKELY'}
        if (safe.get('adult') in unsafe_levels or
                safe.get('violence') in unsafe_levels):
            return {
                'verdict':    'FAIL',
                'confidence': 99.0,
                'reason':     'Image contains inappropriate content.',
                'labels':     [],
            }

        # ── Label analysis ────────────────────────────────────
        labels_raw = response.get('labelAnnotations', [])
        label_names = [l['description'].lower() for l in labels_raw]
        label_scores = {l['description'].lower(): l['score'] for l in labels_raw}

        civic_matches      = [l for l in label_names if any(c in l for c in CIVIC_LABELS)]
        rejection_matches  = [l for l in label_names if any(r in l for r in REJECTION_LABELS)]

        civic_score = sum(label_scores.get(l, 0) for l in civic_matches)

        if rejection_matches and not civic_matches:
            return {
                'verdict':    'FAIL',
                'confidence': round(min(len(rejection_matches) * 30, 95), 1),
                'reason':     f"Image appears unrelated to a civic issue. Detected: {', '.join(rejection_matches[:3])}.",
                'labels':     label_names[:8],
            }

        if civic_matches:
            confidence = round(min(civic_score * 100, 98), 1)
            return {
                'verdict':    'PASS',
                'confidence': confidence,
                'reason':     f"Image verified as civic issue. Detected: {', '.join(civic_matches[:3])}.",
                'labels':     label_names[:8],
            }

        # No strong signal either way → manual review
        return {
            'verdict':    'REVIEW',
            'confidence': 30.0,
            'reason':     f"Could not confirm this is a civic issue. Detected: {', '.join(label_names[:3])}. Manual review needed.",
            'labels':     label_names[:8],
        }

    except urllib.error.URLError as e:
        logger.warning(f"Vision API network error: {e}")
        return {
            'verdict':    'REVIEW',
            'confidence': 0.0,
            'reason':     'AI service temporarily unavailable. Manual review required.',
            'labels':     [],
        }
    except Exception as e:
        logger.error(f"Vision API unexpected error: {e}")
        return {
            'verdict':    'REVIEW',
            'confidence': 0.0,
            'reason':     'AI analysis failed. Manual review required.',
            'labels':     [],
        }
