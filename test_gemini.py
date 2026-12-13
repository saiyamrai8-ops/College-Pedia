"""
Quick API key validation script for College RAG Assistant.
Run: python test_gemini.py
"""

import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY", "")

print("=" * 50)
print("Gemini API Key Diagnostic")
print("=" * 50)

# Basic format check
if not api_key:
    print("❌ ERROR: GEMINI_API_KEY is empty or not found in .env")
    exit(1)

if not api_key.startswith("AIza"):
    print(f"❌ INVALID KEY FORMAT")
    print(f"   Your key starts with: '{api_key[:10]}...'")
    print(f"   Valid Gemini keys MUST start with: 'AIza'")
    print(f"   Expected length: ~39 characters | Your key length: {len(api_key)}")
    print()
    print("👉 Get a valid key at: https://aistudio.google.com/apikey")
    exit(1)

if len(api_key) < 35:
    print(f"❌ KEY TOO SHORT: {len(api_key)} chars (expected ~39)")
    exit(1)

print(f"✅ Key format looks correct (starts with AIza, length={len(api_key)})")
print()
print("Testing live API call...")

try:
    from google import genai
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say 'API key is working!' in exactly those words."
    )
    print(f"✅ SUCCESS: {response.text.strip()}")
    print()
    print("Your API key is valid and ready to use with the RAG app.")

except ImportError:
    print("❌ google-genai not installed. Run: pip install --upgrade google-genai")
except Exception as e:
    print(f"❌ API call failed: {e}")
    print()
    print("👉 Get a fresh key at: https://aistudio.google.com/apikey")
