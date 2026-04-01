import google.generativeai as genai

api_key = 'AIzaSyDRJ4H1qv46Zo5SaeqXJAUMsRiZ10724gw'
genai.configure(api_key=api_key)

try:
    print("Listing models:")
    models = genai.list_models()
    for m in models:
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Error: {e}")
