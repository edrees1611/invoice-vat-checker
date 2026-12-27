import base64
import io
import pandas as pd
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
                {"type": "text", "text": "Reply with three numbers only: the total BEFORE VAT, the VAT, then the total WITH VAT. Copy them from the invoice, do not calculate or guess. No thousands separators. Example: 100,15,115. If any of the three is hard to read, reply with one word only: UNCLEAR"},
                {"type": "image", "data": photo_text, "mime_type": photo.type}
            ]
        )

        try:
            parts = answer.output_text.split(",")
            amount = float(parts[0])
            vat = float(parts[1])
            total = float(parts[2])
            correct = round(amount * 0.15, 2)

            if round(amount + vat, 2) != total:
                result = "🟡 راجعها"
            elif vat == correct:
                result = "✅ صحيحة"
            else:
                result = "❌ غلط"

        except (ValueError, IndexError):
            amount = None
            vat = None
            total = None
            correct = None
            result = "🟡 راجعها"

        rows.append({
            "الفاتورة": photo.name,
            "المبلغ": amount,
            "الضريبة": vat,
            "الإجمالي": total,
            "الضريبة الصحيحة": correct,
            "النتيجة": result
        })

    st.dataframe(rows)

    file = io.BytesIO()
    pd.DataFrame(rows).to_excel(file, index=False)
    st.download_button("تحميل ملف Excel", file.getvalue(), "invoices.xlsx", on_click="ignore")
