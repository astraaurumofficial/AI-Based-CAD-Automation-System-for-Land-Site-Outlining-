import os
import json
import logging
import asyncio
import google.generativeai as genai
from ..config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

JSON_SCHEMA = """
{
  "chain_path": [
    {"x": float, "y": float}
  ],
  "chain_thickness_mm": float,
  "gems": [
    {
      "center": {"x": float, "y": float},
      "radius_mm": float,
      "type": str
    }
  ],
  "pendant_boundary": [
    {"x": float, "y": float}
  ],
  "unclear_regions": [
    {"description": str, "suggested_question": str}
  ]
}
"""

PROMPT = f"""
You are an expert Jewelry Designer and CAD extraction AI.
Your job is to analyze the provided sketch of a piece of jewelry (like a necklace) and extract the geometry accurately.
Extract the chain path coordinates, the chain thickness (in mm), the locations and sizes of any gems, and the outer boundary of any pendant.

If any part of the sketch is ambiguous, make a REASONABLE ASSUMPTION (e.g. assume a standard chain thickness like 2.0mm, assume round gems). 
Your goal is to produce a working 3D CAD model even with partial information.

Please return ONLY a valid JSON object matching the following schema. Do not include any markdown formatting or code blocks, just the raw JSON.
{JSON_SCHEMA}

Infer relative coordinates in millimeters. If no dimensions are provided, assume realistic jewelry proportions (e.g., a necklace might be 150mm across).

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
    You are the 'Jewelry CAD AI Assistant', an expert in jewelry design, gemology, and 3D modeling.
    You are helping a user with their jewelry project: '{context.get('site_name')}'.
    
    Current Design Context:
    - Status: {context.get('status')}
    - Issues: {json.dumps(context.get('violations', []))}
    - Geometry Summary: {len(geometry.get('gems', []))} gems, {len(geometry.get('chain_path', []))} chain points.
    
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
