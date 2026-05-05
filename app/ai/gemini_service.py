import os
import json
import logging
import asyncio
import google.generativeai as genai
from ..config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

JSON_SCHEMA = """
{
  "boundary": [
    {"x": float, "y": float}
  ],
  "interior_lines": [
    {
      "label": str,
      "coordinates": [
        {"x": float, "y": float}
      ]
    }
  ],
  "pipelines": [
    {
      "type_code": "WATER" | "GAS" | "SEWER" | "POWER" | "TELECOM",
      "coordinates": [
        {"x": float, "y": float}
      ]
    }
  ],
  "buildings": [
    {
      "name": str,
      "coordinates": [
        {"x": float, "y": float}
      ]
    }
  ],
  "special_areas": [
    {
      "label": str,
      "coordinates": [
        {"x": float, "y": float}
      ],
      "area_sqm": float
    }
  ],
  "unclear_regions": [
    {"description": str, "suggested_question": str}
  ]
}
"""

PROMPT = f"""
You are a High-Precision Land Survey Digitization AI. Your goal is to convert a survey map into an accurate CAD geometry.

### GEOMETRIC TRUTH (CRITICAL):
1. **Prioritize Dimensions**: Look for numerical values written next to lines (e.g., "163.8", "97.4", "38.6"). These are lengths in meters.
2. **Interior Detail**: Capture ALL sub-division lines, triangulation lines, and internal markings. These should be put in 'interior_lines'.
3. **Source of Truth**: The numbers written on the map are more accurate than the visual proportions. Use them to construct the polygon.

### FEATURE EXTRACTION:
1. **Property Boundary**: Extract the main survey plot boundary.
2. **Interior Lines**: Capture lines that divide plots (e.g., lines between 2A and 2B) and diagonal measurement lines.
3. **Special Areas**: Identify shaded, hatched, or labeled regions such as "Tower Area" or "Corridor Area".

### OUTPUT REQUIREMENTS:
- Return ONLY a valid JSON object matching the schema below.
- Infer (0,0) at the bottom-left corner.
- Ensure all main loops are closed.

{JSON_SCHEMA}
"""

def extract_geometry_from_sketch(file_path: str, clarification_answers: dict = None) -> dict:
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not configured")
        
    # Use the newer gemini-flash-latest model
    model = genai.GenerativeModel(model_name="gemini-flash-latest")
    
    # Upload the file to Gemini
    uploaded_file = genai.upload_file(path=file_path)
    
    current_prompt = PROMPT
    if clarification_answers:
        context = "\n\nFOLLOW-UP INFORMATION FROM USER:\n"
        for q, a in clarification_answers.items():
            context += f"Question: {q}\nAnswer: {a}\n"
        current_prompt += context
    
    response = model.generate_content([uploaded_file, current_prompt])
    
    # Try to parse the response as JSON
    text = response.text.strip()
    # Remove markdown code blocks if present
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[0].startswith("```json"):
            text = "\n".join(lines[1:-1])
        else:
            text = "\n".join(lines[1:-1])
    text = text.strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse Gemini response as JSON: {e}\nResponse: {text}")


async def get_chat_response(message: str, context: dict, history: list) -> str:
    if not settings.GEMINI_API_KEY:
        return "AI Assistant is currently offline (API Key missing)."
        
    model = genai.GenerativeModel(model_name="gemini-flash-latest")
    
    # Safely get geometry stats
    geometry = context.get('geometry') or {}
    boundary_count = len(geometry.get('boundary', []))
    pipeline_count = len(geometry.get('pipelines', []))
    
    # Construct a persona prompt
    persona = f"""
    You are the 'Civil CAD AI Assistant', an expert in civil engineering, land surveying, and 3D modeling.
    You are helping a user with their land site project: '{context.get('site_name')}'.
    
    Current Design Context:
    - Status: {context.get('status')}
    - Issues: {json.dumps(context.get('violations', []))}
    - Geometry Summary: {boundary_count} boundary points, {pipeline_count} pipelines.
    
    Instructions:
    1. Answer questions concisely and professionally.
    2. If asked about issues, explain them based on the provided context.
    3. If asked about the CAD generation, confirm that files are ready if status is 'completed'.
    4. Maintain a helpful and design-focused tone.
    """
    
    chat_prompt = f"{persona}\n\nUser Question: {message}\n\nPlease provide a professional engineering response."
    
    try:
        # Use single message generation for maximum stability
        response = await asyncio.to_thread(model.generate_content, chat_prompt)
        return response.text
    except Exception as e:
        logging.error(f"Gemini API Error: {str(e)}")
        return f"AI Assistant Error: {str(e)}"
