# HomeKart — local marketplace prototype
Open this folder in VS Code. Existing MySQL users: do NOT rerun database scripts if already imported. They are included for reference/fresh setup. The app uses the existing homekart schema on port 3307.

PowerShell from project root:
```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```
Edit backend/.env with your MySQL password and a random secret (generate with `python -c "import secrets; print(secrets.token_hex(32))"`). Then:
```
.\.venv\Scripts\python.exe backend\app.py
```
Open http://127.0.0.1:5000. Register new customer and seller accounts; seeded sellers cannot log in. Browse/filter products, deals, create seller listings, remove listings, place single-product orders, send customization requests. Category labels support Telugu; voice depends on browser support. Product art uses emoji placeholders. Locality filter is text, not GPS.

Razorpay: enter TEST keys in .env, enable capture in gateway settings, and test UPI/card using supported test methods. Checkout uses hosted gateway; server verifies signature, amount, currency and capture. For webhook testing configure a public HTTPS test endpoint and matching secret; never expose Flask dev server publicly. No real payment tested. Payment method selected is a preference; gateway checkout may offer other methods. Pending online orders reserve stock; cancellation/retry/reconciliation and stock release must be implemented before production. No refunds, seller settlements, multi-item cart, combo checkout, seller customization inbox, order status editing or full translation yet. No live deployment. Use only local test data. Production needs restricted DB user, HTTPS, security review and payment lifecycle completion.

Analytics: install Java compatible with PySpark and `pip install pyspark` in environment; run `python analytics/sales.py`. This analyzes catalog CSV, not actual sales.
