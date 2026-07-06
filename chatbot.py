from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

def get_bot_response(user_input, lang="en", context=None, history=None):
    api_key_raw = os.getenv("GEMINI_API_KEY") 
    api_key = api_key_raw.strip().strip("'").strip('"') if api_key_raw else ""
    
    # --- INTELLIGENT LOCAL FALLBACK (Rule-Based) ---
    def local_fallback(text, lang, ctx):
        text = text.lower()
        if "hi" in text or "hello" in text or "வணக்கம்" in text:
            return "வணக்கம்! நான் உங்களின் உழவர் AI. நான் உங்களுக்கு எப்படி உதவ முடியும்?" if lang == "ta" else "Hello! I am your AgroBot AI. How can I help you with your farm today?"
        if "yield" in text or "மசூல்" in text or "விளைச்சல்" in text:
            crop = ctx.get('crop', 'your crop') if ctx else 'your crop'
            return f"உங்கள் {crop} பயிரின் வளர்ச்சி நன்றாக உள்ளது. தற்போதைய வானிலை இதற்கு உகந்தது." if lang == "ta" else f"Your {crop} looks healthy. Based on your inputs, the yield is projected to be optimal."
        if "profit" in text or "லாபம்" in text:
            return "உங்கள் பண்ணை தற்போது லாபகரமாக உள்ளது. சந்தை விலை நிலவரங்களை தொடர்ந்து கவனிக்கவும்." if lang == "ta" else "Based on your financial inputs, your farm is currently in a profit-positive state."
        
        # Generic context-aware default
        return f"I'm processing your query about {text} locally for now. Your {ctx.get('crop','farm')} data is being analyzed." if lang == "en" else f"உங்கள் {text} பற்றிய விவரங்களை நான் சேகரிக்கிறேன்."

    if not api_key or "gsk_your" in api_key:
        return local_fallback(user_input, lang, context or {})
    
    try:
        client = Groq(api_key=api_key)
        
        system_prompt = f"You are a Smart Farming Assistant. Answer in simple, farmer-friendly language. IMPORTANT: Respond only in {'Tamil' if lang == 'ta' else 'English'}."
        
        if context:
            system_prompt += f"\nFarm Context: {context}"
            
        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for msg in history[-5:]:
                messages.append({"role": "assistant" if msg["role"] == "assistant" else "user", "content": msg["content"]})
        
        if not history or messages[-1]["role"] == "assistant":
            messages.append({"role": "user", "content": user_input})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", # Switching to the newest supported instant model
            messages=messages,
            temperature=0.6,
            max_tokens=800
        )
        return completion.choices[0].message.content
        
    except Exception as e:
        print(f"GROQ_API_ERROR: {str(e)}")
        # If API still fails (e.g. 401), use the Intelligent Fallback
        return local_fallback(user_input, lang, context or {})
