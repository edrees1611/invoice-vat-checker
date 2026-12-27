import base64
import io
import json
import pandas as pd
import streamlit as st
from google import genai

PROMPT = """Read this Saudi purchase invoice and reply with JSON only, using these keys:
date (YYYY-MM-DD), invoice_number, vat_number (the SELLER's VAT number), supplier,
amount (before discount and VAT), discount (0 if none), vat, total (with VAT).
Copy the values exactly as printed. Do not calculate, correct or guess.
Write amounts as numbers without thousands separators.
If a value is missing or hard to read, use null."""

COLUMNS = ["الملف", "التاريخ", "رقم الفاتورة", "الرقم الضريبي", "اسم المورد", "المبلغ قبل",
           "الخصم", "المبلغ الخاضع", "الضريبة", "شامل", "النتيجة", "السبب"]


def check(net, vat, total, vat_number):
    correct = round(net * 0.15, 2)

    if abs(net + vat - total) > 0.05:
        return "🟡 راجعها", "المبلغ والضريبة لا يساويان الإجمالي"
    if abs(vat - correct) > 0.05:
        return "❌ اطلب فاتورة معدلة", f"الضريبة الصحيحة {correct}"
    if len(vat_number) != 15 or vat_number[0] != "3" or vat_number[-1] != "3":
        return "🟡 راجعها", "شكل الرقم الضريبي غير صحيح"
    return "✅ سجّلها", ""


st.title("فاحص ضريبة الفواتير")
st.warning("نسخة تجريبية: ارفع فواتير وهمية فقط، ولا ترفع فواتير حقيقية")

photos = st.file_uploader("ارفع صور الفواتير", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

if photos:
    client = genai.Client()
    rows = []
    seen = {}

    for photo in photos:
        photo_text = base64.b64encode(photo.getvalue()).decode()

        answer = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=[
                {"type": "text", "text": PROMPT},
                {"type": "image", "data": photo_text, "mime_type": photo.type}
            ]
        )

        row = {"الملف": photo.name}

        try:
            text = answer.output_text
            data = json.loads(text[text.find("{"):text.rfind("}") + 1])

            amount = float(data["amount"])
            discount = float(data["discount"] or 0)
            vat = float(data["vat"])
            total = float(data["total"])
            net = round(amount - discount, 2)
            vat_number = str(data["vat_number"])

            row["التاريخ"] = data["date"]
            row["رقم الفاتورة"] = str(data["invoice_number"])
            row["الرقم الضريبي"] = vat_number
            row["اسم المورد"] = data["supplier"]
            row["المبلغ قبل"] = amount
            row["الخصم"] = discount
            row["المبلغ الخاضع"] = net
            row["الضريبة"] = vat
            row["شامل"] = total
            row["النتيجة"], row["السبب"] = check(net, vat, total, vat_number)

            key = (row["رقم الفاتورة"], str(data["date"]), total)
            if key in seen and "None" not in key:
                row["النتيجة"] = "🔁 مكررة"
                row["السبب"] = f"نفس الفاتورة في {seen[key]}"
            else:
                seen[key] = photo.name

        except (ValueError, TypeError, KeyError):
            row["النتيجة"] = "🟡 راجعها"
            row["السبب"] = "الصورة غير واضحة أو فيها بيانات ناقصة"

        rows.append(row)

    table = pd.DataFrame(rows, columns=COLUMNS)
    st.dataframe(table)

    file = io.BytesIO()
    table.to_excel(file, index=False)
    st.download_button("تحميل ملف Excel", file.getvalue(), "invoices.xlsx", on_click="ignore")
