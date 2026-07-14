from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
import sqlite3
import json

app = FastAPI()
cache_db = "eam_cache.db"

@app.get("/")
def home():
    html_home = """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>سامانه پیش‌بینی خرابی (توزیع شده)</title>
        <style>
            body { font-family: Tahoma, sans-serif; background-color: #f3f4f6; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .box { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; max-width: 500px; }
            h2 { color: #1e3a8a; }
            p { color: #4b5563; line-height: 1.6; }
            .code-sample { background: #f8fafc; padding: 10px; border-radius: 6px; font-family: monospace; color: #0f172a; direction: ltr; }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>⚙️ سامانه توزیع‌شده پیش‌بینی خرابی تجهیزات (Cache Schema)</h2>
            <p>سرویس با موفقیت راه‌اندازی شد.</p>
            <p>برای بررسی وضعیت هر دستگاه، کد آن را به انتهای آدرس مرورگر اضافه کنید. مانند:</p>
            <div class="code-sample">http://127.0.0.1:8000/api/v1/predict/EQ-001</div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_home)

@app.get("/api/v1/predict/{equipment_code}", response_class=HTMLResponse)
async def get_equipment_status(equipment_code: str):
    try:
        conn = sqlite3.connect(cache_db)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM cache WHERE key = ?", (f"eam:status:{equipment_code}",))
        row = cursor.fetchone()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا در اتصال به دیتابیس کش: {str(e)}")
    
    if not row:
        raise HTTPException(status_code=404, detail="اطلاعات دستگاه یافت نشد. ابتدا فایل worker.py را اجرا کنید.")
        
    try:
        data = json.loads(row[0])
    except Exception:
        raise HTTPException(status_code=500, detail="فرمت داده‌های ذخیره شده در کش معتبر نیست.")
    
    # تنظیمات گرافیکی بر اساس وضعیت خرابی
    if int(data.get("prediction", 0)) == 1:
        status_fa = "🚨 خطر / نیازمند تعمیرات فوری"
        bg_color = "#fee2e2"
        text_color = "#991b1b"
        border_color = "#fca5a5"
        recommendation = "فوری: اعزام تیم فنی جهت بررسی لرزش یا دمای بالا به محل استقرار دستگاه."
    else:
        status_fa = "✅ نرمال / بدون مشکل"
        bg_color = "#dcfce7"
        text_color = "#166534"
        border_color = "#86efac"
        recommendation = "وضعیت پایدار است. سرویس دوره‌ای بعدی طبق برنامه انجام شود."

    # استخراج امن و رند کردن مقادیر سنسورها تا ۲ رقم اعشار
    temp_rounded = round(float(data.get('temp', 0)), 2)
    vib_rounded = round(float(data.get('vib', 0)), 2)
    prob_rounded = round(float(data.get('failure_probability', 0)), 2)
    age_value = data.get('age', 0)

    html_content = f"""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>گزارش وضعیت دستگاه {equipment_code}</title>
        <style>
            body {{ font-family: Tahoma, sans-serif; background-color: #f1f5f9; padding: 50px 20px; margin: 0; direction: rtl; }}
            .card {{ background: white; max-width: 500px; margin: 0 auto; padding: 30px; border-radius: 16px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }}
            h2 {{ color: #1e3a8a; margin-top: 0; border-bottom: 2px solid #f1f5f9; padding-bottom: 15px; font-size: 1.4rem; }}
            .status-box {{ background-color: {bg_color}; color: {text_color}; border: 1px solid {border_color}; padding: 15px; border-radius: 10px; font-weight: bold; margin: 20px 0; text-align: center; font-size: 1.2rem; }}
            .row {{ display: flex; justify-content: space-between; padding: 12px 5px; border-bottom: 1px dashed #e2e8f0; font-size: 1.05rem; }}
            .label {{ font-weight: 600; color: #475569; }}
            .value {{ color: #0f172a; font-weight: bold; }}
            .recommendation {{ background: #f8fafc; border-right: 4px solid #3b82f6; padding: 15px; margin-top: 20px; border-radius: 6px; line-height: 1.6; color: #334155; font-size: 0.95rem; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>📊 وضعیت سیستم: {equipment_code}</h2>
            
            <div class="status-box">
                {status_fa}
            </div>
            
            <div class="row">
                <span class="label">🌡️ دما:</span>
                <span class="value">{temp_rounded} °C</span>
            </div>
            <div class="row">
                <span class="label">📳 لرزش:</span>
                <span class="value">{vib_rounded} mm/s</span>
            </div>
            <div class="row">
                <span class="label">⏳ عمر دستگاه:</span>
                <span class="value">{age_value} سال</span>
            </div>
            <div class="row">
                <span class="label">🎲 احتمال خرابی:</span>
                <span class="value" style="color: {text_color};">{prob_rounded}%</span>
            </div>
            
            <div class="recommendation">
                <strong>📌 توصیه هوش مصنوعی:</strong><br style="margin-bottom: 5px;">
                {recommendation}
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
