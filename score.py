import base64
from google import genai

client = genai.Client()

for name in ["inv1.png", "inv2.png", "inv3.png", "inv4.png", "inv5.png"]:
    photo = open(name, "rb").read()
    photo_text = base64.b64encode(photo).decode()

    answer = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=[
            {"type": "text", "text": "Reply with two numbers only: the total BEFORE VAT, then the VAT. Copy them from the invoice, do not calculate. Example: 100,15"},
            {"type": "image", "data": photo_text, "mime_type": "image/png"}
        ]
    )

    parts = answer.output_text.split(",")
    amount = float(parts[0])
    vat = float(parts[1])
    correct = round(amount * 0.15, 2)

    if vat == correct:
        print(name, amount, vat, "OK")
    else:
        print(name, amount, vat, "Wrong! VAT should be", correct)
