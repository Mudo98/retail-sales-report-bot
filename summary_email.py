import csv
import os
import smtplib
from collections import defaultdict
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Resolve paths relative to this script's folder (crucial for Task Scheduler)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
CSV_PATH = os.path.join(BASE_DIR, "sales.csv")
LOG_PATH = os.path.join(BASE_DIR, "run_log.txt")

# Load environment variables from .env
load_dotenv(ENV_PATH)

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")
RESTOCK_THRESHOLD = int(os.getenv("RESTOCK_THRESHOLD", 5))


def write_log(status: str, rows_processed: int):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} | Status: {status} | Rows processed: {rows_processed}\n"
    with open(LOG_PATH, mode="a", encoding="utf-8") as log_file:
        log_file.write(log_entry)


def analyze_sales(csv_filepath):
    total_revenue = 0.0
    transaction_count = 0
    item_quantities = defaultdict(int)
    low_stock_items = []

    with open(csv_filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            item = row["item_name"].strip()
            qty = int(row["quantity_sold"])
            price = float(row["price"])
            stock = int(row["stock_remaining"])

            # 1. Total revenue
            total_revenue += qty * price
            # 2. Number of transactions (rows)
            transaction_count += 1
            # 3. Track quantities per item for top-seller
            item_quantities[item] += qty
            # 4. Check restock flag
            if stock <= RESTOCK_THRESHOLD:
                low_stock_items.append(f"{item} ({stock} left)")

    top_item = max(item_quantities.items(), key=lambda x: x[1]) if item_quantities else ("N/A", 0)

    return {
        "total_revenue": total_revenue,
        "transactions": transaction_count,
        "top_item_name": top_item[0],
        "top_item_qty": top_item[1],
        "low_stock": low_stock_items,
    }


def build_html_email(metrics):
    if metrics["low_stock"]:
        stock_html = "<ul style='color: #d9534f;'>" + "".join(
            f"<li><strong>{item}</strong></li>" for item in metrics["low_stock"]
        ) + "</ul>"
    else:
        stock_html = "<p style='color: #28a745;'>All items are above restock levels.</p>"

    return f"""
    <html>
      <body style="font-family: Arial, sans-serif; color: #333; line-height: 1.6;">
        <h2 style="color: #2c3e50;">Daily Retail Sales Summary</h2>
        <table style="border-collapse: collapse; width: 100%; max-width: 450px;">
          <tr>
            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Total Revenue</strong></td>
            <td style="padding: 8px; border: 1px solid #ddd;">KES {metrics['total_revenue']:,.2f}</td>
          </tr>
          <tr>
            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Total Transactions</strong></td>
            <td style="padding: 8px; border: 1px solid #ddd;">{metrics['transactions']}</td>
          </tr>
          <tr>
            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Top-Selling Item</strong></td>
            <td style="padding: 8px; border: 1px solid #ddd;">{metrics['top_item_name']} ({metrics['top_item_qty']} units)</td>
          </tr>
        </table>
        <h3 style="color: #2c3e50; margin-top: 20px;">Restock Alerts (Threshold &le; {RESTOCK_THRESHOLD})</h3>
        {stock_html}
      </body>
    </html>
    """


def send_email(html_content):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Daily Shop Sales Summary (6:00 PM Report)"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL

    msg.attach(MIMEText(html_content, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())
    print("Summary email sent successfully!")


if __name__ == "__main__":
    rows_count = 0
    try:
        sales_metrics = analyze_sales(CSV_PATH)
        rows_count = sales_metrics["transactions"]
        html_body = build_html_email(sales_metrics)
        send_email(html_body)
        write_log("SUCCESS", rows_count)
    except Exception as e:
        write_log(f"ERROR ({e})", rows_count)
        print(f"Error running sales summary: {e}")
