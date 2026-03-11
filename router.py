import json
import os
from typing import Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv
from prompts import CLASSIFIER_PROMPT, EXPERT_PROMPTS, UNCLEAR_RESPONSE

# Load environment variables
load_dotenv()

# Initialize Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Configure logging to file
LOG_FILE = "route_log.jsonl"

# Model pool to handle tight free-tier quotas
MODEL_POOL = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-2.0-flash-001",
    "gemini-2.0-flash-lite-001",
    "gemini-flash-latest",
    "gemini-pro-latest",
    "gemini-pro",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.5-flash-lite"
]

def generate_content_with_fallback(prompt, generation_config=None, system_instruction=None):
    """
    Attempts to generate content by falling back through the model pool.
    """
    for model_name in MODEL_POOL:
        try:
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=system_instruction
            )
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )
            return response
        except Exception as e:
            err_msg = str(e).lower()
            if "429" in err_msg or "quota" in err_msg or "404" in err_msg or "not found" in err_msg:
                continue # Try next model
            raise e
    raise Exception("All models in pool exhausted or failed.")

def classify_intent(message: str) -> Dict[str, Any]:
    """
    Classifies the user's intent using Gemini with fallback.
    """
    try:
        prompt = CLASSIFIER_PROMPT.format(message=message)
        
        response = generate_content_with_fallback(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        
        content = response.text.strip()
        
        # Clean markdown code blocks if present
        if content.startswith("```"):
            lines = content.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            content = "\n".join(lines).strip()
            
        result = json.loads(content)
        
        # Validate structure
        if "intent" not in result or "confidence" not in result:
            raise ValueError("Invalid JSON structure from Gemini")
            
        return result
        
    except Exception as e:
        import traceback
        with open("error_log.txt", "a") as ef:
            ef.write(f"Error in classify_intent: {e}\n")
            ef.write(traceback.format_exc() + "\n")
        # Default to unclear on any failure
        return {"intent": "unclear", "confidence": 0.0}

def route_and_respond(message: str, intent_data: Dict[str, Any]) -> str:
    """
    Routes the message to the appropriate expert persona and returns the response.
    """
    intent = intent_data.get("intent", "unclear")
    confidence = intent_data.get("confidence", 0.0)
    
    # Confidence threshold check
    if confidence < 0.7:
        intent = "unclear"
    
    if intent == "unclear" or intent not in EXPERT_PROMPTS:
        return UNCLEAR_RESPONSE
    
    try:
        system_prompt = EXPERT_PROMPTS[intent]
        
        response = generate_content_with_fallback(
            prompt=message,
            system_instruction=system_prompt
        )
        
        return response.text.strip()
        
    except Exception as e:
        print(f"Error in route_and_respond: {e}")
        return "I encountered an error while processing your request. Please try again later."

def log_request(user_message: str, intent_data: Dict[str, Any], final_response: str):
    """
    Logs the request and response to a JSON Lines file.
    """
    log_entry = {
        "intent": intent_data.get("intent"),
        "confidence": intent_data.get("confidence"),
        "user_message": user_message,
        "final_response": final_response
    }
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")
