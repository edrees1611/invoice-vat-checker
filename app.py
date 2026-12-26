import base64
import streamlit as st
from google import genai

st.title("فاحص ضريبة الفواتير")
photo = st.file_uploader("ارفع صورة الفاتورة", type=["png", "jpg", "jpeg"])

if photo:
    st.image(photo, width=300)
    photo_text = base64.b64encode(photo.getvalue()).decode()

    client = genai.Client()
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

    st.write("المبلغ قبل الضريبة:", amount)
    st.write("الضريبة المكتوبة:", vat)

    if vat == correct:
        st.success("الضريبة صحيحة")
    else:
        st.error(f"الضريبة غلط، والصحيح {correct}")
