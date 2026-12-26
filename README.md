# Invoice VAT Checker

Reads invoice photos with AI and checks that the 15% Saudi VAT is correct.

## The problem

Suppliers sometimes send invoices with the wrong VAT. Checking each one by hand is slow.

## How it works

1. The program sends the invoice photo to Google Gemini.
2. Gemini reads two numbers: the total before VAT, and the VAT.
3. Python calculates 15% and compares it with the VAT on the invoice.

The AI only reads. The calculation is done in code, so the maths does not depend on the AI.

## Results

Correct on 5 of 5 sample invoices, including tilted photos.

| Invoice | Before VAT | VAT | Result |
| --- | --- | --- | --- |
| inv1.png | 500 | 75 | OK |
| inv2.png | 1200 | 150 | Wrong, should be 180 |
| inv3.png | 250.40 | 37.56 | OK |
| inv4.png | 3450 | 517.50 | OK |
| inv5.png | 640 | 64 | Wrong, should be 96 |

## What I learned

In an early text test, a vague prompt returned the total with VAT (450) instead of the amount before VAT (400). A clearer prompt fixed it.

## Limits

- Tested on 5 sample invoices only. None of them are real.
- Supports the 15% rate only.

## Run it

```
pip install -U google-genai
export GEMINI_API_KEY="your-key"
python score.py
```

## بالعربي

برنامج يقرأ صور الفواتير بالذكاء الاصطناعي، ويتأكد أن ضريبة القيمة المضافة 15% محسوبة صح.
