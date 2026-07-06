import google.generativeai as genai

GEMINI_API_KEY = "AIzaSyBC1mN23Tl2WO8jpr3b-NfGE2tRJFovWbE"
genai.configure(api_key=GEMINI_API_KEY)

print("Available Models:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
