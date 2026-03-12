import google.generativeai as genai
from django.conf import settings
import json


def get_gemini_model():
    """Initialize and return Gemini AI model."""
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
    return model


def analyze_conversation(transcript, language='en'):
    """
    Analyze doctor-patient conversation using Gemini AI.
    Returns structured diagnosis data.
    """
    model = get_gemini_model()

    prompt = f"""You are an AI medical assistant. Analyze the following doctor-patient conversation transcript.
The conversation may be in {language} or any other language - understand it regardless of language.

Transcript:
{transcript}

Please provide your analysis in the following JSON format ONLY (no markdown, no code blocks, just pure JSON):
{{
    "problem_statements": [
        "Brief precise problem statement 1",
        "Brief precise problem statement 2",
        "Brief precise problem statement 3",
        "Brief precise problem statement 4",
        "Brief precise problem statement 5"
    ],
    "diagnosis_summary": "A detailed diagnosis summary in 3-4 sentences",
    "symptoms_identified": ["symptom1", "symptom2", "symptom3"],
    "severity": "mild/moderate/severe",
    "recommended_tests": ["test1", "test2"],
    "advice": "Brief medical advice for the patient"
}}

IMPORTANT: Return ONLY valid JSON. No markdown formatting, no code blocks, no explanatory text.
Provide exactly 4-5 problem statements that are precise and detailed.
"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        # Clean up any markdown formatting
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        result = json.loads(response_text)
        return {'success': True, 'data': result}
    except json.JSONDecodeError:
        return {
            'success': True,
            'data': {
                'problem_statements': [response.text[:200] if response else 'Analysis pending'],
                'diagnosis_summary': response.text if response else 'Unable to parse AI response',
                'symptoms_identified': [],
                'severity': 'unknown',
                'recommended_tests': [],
                'advice': ''
            }
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def search_medicines(query):
    """Search medicines using Gemini AI for suggestions."""
    model = get_gemini_model()

    prompt = f"""Given the medical condition or symptom: "{query}"
Suggest 5 commonly prescribed medicines. Return as JSON array ONLY (no markdown):
[
    {{"name": "Medicine Name", "generic_name": "Generic Name", "category": "tablet/capsule/syrup", "typical_dosage": "dosage info"}},
]
Return ONLY valid JSON array."""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        suggestions = json.loads(response_text)
        return {'success': True, 'suggestions': suggestions}
    except Exception as e:
        return {'success': False, 'error': str(e)}
