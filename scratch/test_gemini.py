import os
from google.generativeai import GenerativeModel
import google.generativeai as genai

# Setup API Key
api_key = "AIzaSyCY9hI4SCMfhmhvlsqI35kGDvBgmAOczgA"
genai.configure(api_key=api_key)

models_to_test = [
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-pro",
    "gemini-2.5-flash"
]

print("Testing Gemini models...")
for model_name in models_to_test:
    print(f"\nTesting model: '{model_name}'")
    try:
        model = GenerativeModel(model_name)
        response = model.generate_content("Tuliskan kelanjutan dari kalimat ini dalam 3 kata saja: Dalam rangka meningkatkan")
        print(f"Success! Response: '{response.text.strip()}'")
    except Exception as e:
        print(f"Failed for '{model_name}': {e}")
