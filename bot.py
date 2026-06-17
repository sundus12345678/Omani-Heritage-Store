from google import genai

client = genai.Client(api_key="AIzaSyBS5EocSKreWPrArRkHhCNGLYtyXwWZK4M")

print(" Welcome to Oman Shop Assistant (New Version)")
print("🤖 Type 'exit' to quit")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["exit", "خروج"]: break

    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=user_input
        )
        print("🤖 Salim:", response.text)
    except Exception as e:
        print("⚠️ Error:", e)