from google import genai

client = genai.Client(api_key="AIzaSyBS5EocSKreWPrArRkHhCNGLYtyXwWZK4M")

print("🔍 Available Gemini Models:\n")

try:
    for m in client.models.list():
        print("✅", m.name)

except Exception as e:
    print("❌ Error:", e)