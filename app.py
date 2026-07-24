from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_NAME = "tailoring_app.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS Transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        type TEXT, amount REAL, desc TEXT, date TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS KharjKar (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item_name TEXT, quantity REAL, unit TEXT, 
                        unit_price REAL, total_price REAL, model_link TEXT, date TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS Models (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT, cut_count INTEGER, total_cost REAL, suggested_price REAL)''')
    conn.commit()
    conn.close()

init_db()

# قالب ساده HTML برای نمایش پنل در مرورگر
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>سامانه مدیریت تولیدی و خیاطی</title>
    <style>
        body { font-family: Tahoma, sans-serif; background-color: #f4f4f9; margin: 0; padding: 20px; }
        .container { max-width: 600px; margin: auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h2 { color: #333; text-align: center; }
        .section { margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fafafa; }
        label { display: block; margin-top: 10px; font-weight: bold; }
        input, select { width: 100%; padding: 8px; margin-top: 5px; box-sizing: border-box; }
        button { background-color: #4CAF50; color: white; padding: 10px; border: none; width: 100%; margin-top: 15px; cursor: pointer; border-radius: 4px; font-size: 16px; }
        button:hover { background-color: #45a049; }
        .report { background: #e8f5e9; padding: 10px; margin-top: 10px; border-radius: 4px; }
    </style>
</head>
<body>
<div class="container">
    <h2>سامانه مدیریت تولیدی و خیاطی</h2>
    
    <!-- بخش مالی -->
    <div class="section">
        <h3>ثبت تراکنش مالی</h3>
        <form method="POST" action="/add_transaction">
            <label>نوع تراکنش:</label>
            <select name="type">
                <option value="واریز">واریز</option>
                <option value="برداشت">برداشت</option>
            </select>
            <label>مبلغ (تومان):</label>
            <input type="number" name="amount" required>
            <label>توضیحات:</label>
            <input type="text" name="desc">
            <button type="submit">ثبت تراکنش</button>
        </form>
    </div>

    <!-- بخش خرج کار -->
    <div class="section">
        <h3>ثبت خرج کار (لوازم جانبی)</h3>
        <form method="POST" action="/add_kharjkar">
            <label>نام اقلام (مثل دکمه، زیپ):</label>
            <input type="text" name="item_name" required>
            <label>تعداد / مقدار:</label>
            <input type="number" step="any" name="quantity" required>
            <label>واحد (عدد، متر):</label>
            <input type="text" name="unit" required>
            <label>قیمت هر واحد (تومان):</label>
            <input type="number" step="any" name="unit_price" required>
            <label>مربوط به مدل:</label>
            <input type="text" name="model_link">
            <button type="submit" style="background-color: #ff9800;">ثبت خرج کار</button>
        </form>
    </div>

    <!-- گزارش‌ها -->
    <div class="section">
        <h3>گزارش صندوق</h3>
        <div class="report">
            {% for row in trans_report %}
                <p>{{ row[0] }}: {{ "{:,.0f}".format(row[1]) }} تومان</p>
            {% endfor %}
        </div>
    </div>
</div>
</body>
</html>
'''

@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT type, SUM(amount) FROM Transactions GROUP BY type")
    trans_report = cursor.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, trans_report=trans_report)

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    t_type = request.form['type']
    amount = float(request.form['amount'])
    desc = request.form['desc']
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Transactions (type, amount, desc, date) VALUES (?, ?, ?, datetime('now'))",
                   (t_type, amount, desc))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/add_kharjkar', methods=['POST'])
def add_kharjkar():
    name = request.form['item_name']
    qty = float(request.form['quantity'])
    unit = request.form['unit']
    price = float(request.form['unit_price'])
    model = request.form['model_link']
    total_price = qty * price
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO KharjKar (item_name, quantity, unit, unit_price, total_price, model_link, date) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))",
                   (name, qty, unit, price, total_price, model))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
