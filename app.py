import datetime
import json
import os
from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)
FILE_NAME = "khata_data.json"

def load_data():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as f:
                return json.load(f)
        except:
            pass
    return {"total_cash": 0.0, "total_upi": 0.0, "udhaar_list": []}

def save_data(data):
    with open(FILE_NAME, "w") as f:
        json.dump(data, f, indent=4)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dukan Khata Manager</title>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; background: #eef2f5; margin: 0; padding: 12px; }
        .container { max-width: 480px; margin: auto; background: white; padding: 18px; border-radius: 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h2 { text-align: center; color: #1a73e8; margin-top: 5px; font-size: 22px; }
        .card { background: #e8f0fe; padding: 15px; border-radius: 10px; margin-bottom: 18px; border-left: 5px solid #1a73e8; }
        .card h3 { margin-top: 0; color: #1967d2; font-size: 18px; }
        .stat { display: flex; justify-content: space-between; margin: 8px 0; font-size: 15px; }
        .total { font-weight: bold; font-size: 17px; border-top: 1px solid #cbd5e1; padding-top: 8px; color: #15803d; }
        .section { background: #fafafa; border: 1px solid #e2e8f0; padding: 14px; border-radius: 10px; margin-bottom: 18px; }
        .section h4 { margin-top: 0; color: #334155; font-size: 16px; }
        input, select, button { width: 100%; padding: 10px; margin: 6px 0; border: 1px solid #cbd5e1; border-radius: 8px; box-sizing: border-box; font-size: 14px; }
        button { background: #1a73e8; color: white; font-weight: bold; border: none; cursor: pointer; }
        button:hover { background: #1557b0; }
        .btn-clear { background: #16a34a; padding: 6px 12px; width: auto; font-size: 13px; border-radius: 6px; }
        .udhaar-item { background: #fff; border-left: 4px solid #dc2626; padding: 10px; margin: 8px 0; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    </style>
</head>
<body>
    <div class="container">
        <h2>🏬 DUKAN KHATA MANAGER</h2>
        
        <div class="card">
            <h3>📊 Aaj Ka Hisaab</h3>
            <div class="stat"><span>💵 Cash Sale:</span> <span>₹{{ "%.2f"|format(data.total_cash) }}</span></div>
            <div class="stat"><span>📱 UPI Sale:</span> <span>₹{{ "%.2f"|format(data.total_upi) }}</span></div>
            <div class="stat total"><span>💰 Kul Earning:</span> <span>₹{{ "%.2f"|format(data.total_cash + data.total_upi) }}</span></div>
        </div>

        <div class="section">
            <h4>➕ Naya Cash / UPI Sale Add Karein</h4>
            <form action="/add_sale" method="POST">
                <input type="number" step="0.01" name="amount" placeholder="Kitne rupaye aaye? ₹" required>
                <select name="mode">
                    <option value="1">Cash Payment</option>
                    <option value="2">UPI Payment</option>
                </select>
                <button type="submit">Save Sale</button>
            </form>
        </div>

        <div class="section">
            <h4>⚠️ Naya Udhaar (Khata) Add Karein</h4>
            <form action="/add_udhaar" method="POST">
                <input type="text" name="name" placeholder="Customer Ka Naam" required>
                <input type="number" step="0.01" name="amount" placeholder="Kitna Udhaar? ₹" required>
                <input type="text" name="item" placeholder="Kya Samaan Liya?" required>
                <button type="submit" style="background: #dc2626;">Udhaar Entry Save</button>
            </form>
        </div>

        <div class="section">
            <h4>📋 Baaki Udhaar (Pending)</h4>
            {% if not data.udhaar_list %}
                <p style="color: #16a34a; font-weight: bold; text-align: center;">Ek bhi udhaar nahi hai! Perfect! 👍</p>
            {% else %}
                {% for idx, item in enumerate(data.udhaar_list) %}
                    <div class="udhaar-item">
                        <strong>{{ item.name }}</strong>: ₹{{ item.amount }} ({{ item.item }})
                        <br><small style="color: #64748b;">Time: {{ item.time }}</small>
                        <form action="/clear_udhaar" method="POST" style="margin-top: 8px;">
                            <input type="hidden" name="cust_idx" value="{{ idx }}">
                            <select name="pay_mode" style="width: 60%; display: inline-block;">
                                <option value="1">Cash Aaya</option>
                                <option value="2">UPI Aaya</option>
                            </select>
                            <button type="submit" class="btn-clear">Paise Jama Karein</button>
                        </form>
                    </div>
                {% endfor %}
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    data = load_data()
    return render_template_string(HTML_TEMPLATE, data=data, enumerate=enumerate)

@app.route("/add_sale", methods=["POST"])
def add_sale():
    data = load_data()
    amount = float(request.form.get("amount", 0))
    mode = request.form.get("mode")
    if mode == '1':
        data["total_cash"] += amount
    else:
        data["total_upi"] += amount
    save_data(data)
    return redirect(url_for("index"))

@app.route("/add_udhaar", methods=["POST"])
def add_udhaar():
    data = load_data()
    name = request.form.get("name").strip()
    amount = float(request.form.get("amount", 0))
    item = request.form.get("item").strip()
    time_now = datetime.datetime.now().strftime('%d-%m %H:%M')
    data["udhaar_list"].append({"name": name, "amount": amount, "item": item, "time": time_now})
    save_data(data)
    return redirect(url_for("index"))

@app.route("/clear_udhaar", methods=["POST"])
def clear_udhaar():
    data = load_data()
    cust_idx = int(request.form.get("cust_idx"))
    pay_mode = request.form.get("pay_mode")
    if 0 <= cust_idx < len(data["udhaar_list"]):
        paid_cust = data["udhaar_list"].pop(cust_idx)
        if pay_mode == '1':
            data["total_cash"] += paid_cust["amount"]
        else:
            data["total_upi"] += paid_cust["amount"]
        save_data(data)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
