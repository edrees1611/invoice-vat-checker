import base64
import streamlit as st
from google import genai

st.title("فاحص ضريبة الفواتير")
st.warning("نسخة تجريبية: ارفع فواتير وهمية فقط، ولا ترفع فواتير حقيقية")

photos = st.file_uploader("ارفع صور الفواتير", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

if photos:
    client = genai.Client()
    rows = []

    for photo in photos:
        photo_text = base64.b64encode(photo.getvalue()).decode()

        answer = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=[
                {"type": "text", "text": "Reply with two numbers only: the total BEFORE VAT, then the VAT. Copy them from the invoice, do not calculate. No thousands separators. Example: 100,15"},
                {"type": "image", "data": photo_text, "mime_type": photo.type}
            ]
        )

        parts = answer.output_text.split(",")
        amount = float(parts[0])
        vat = float(parts[1])
        correct = round(amount * 0.15, 2)

        if vat == correct:
            result = "✅ صحيحة"
        else:
            result = "❌ غلط"

        rows.append({
            "الفاتورة": photo.name,
            "المبلغ": amount,
            "الضريبة": vat,
            "الضريبة الصحيحة": correct,
            "النتيجة": result
        })

    st.dataframe(rows)
