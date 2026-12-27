# Daily Retail Sales Email Summary

An automated Python script that parses a daily retail POS CSV file, calculates key sales metrics, flags low-inventory items, and emails an HTML summary report via Gmail SMTP.

## Client Setup (3 Simple Steps)

1. **Install & Configure:** Download this folder, run `pip install python-dotenv`, and add `SENDER_EMAIL`, `APP_PASSWORD`, `RECIPIENT_EMAIL`, and `RESTOCK_THRESHOLD` to a `.env` file.
2. **Test Once:** Run `python summary_email.py` to verify the email sends and creates `run_log.txt` (which tracks run timestamps, status, and rows processed).
3. **Automate at 6:00 PM Daily:** Schedule `summary_email.py` to run every day at **6:00 PM** using **Windows Task Scheduler** (or `0 18 * * *` in Mac/Linux `crontab -e`).


## Pricing & Business Model Proposal
* **Recommended Charge:** **KES 15,000 – KES 25,000** (approx. $115 – $190 USD) one-off setup fee, plus an optional **KES 2,500/month** (approx. $20 USD) maintenance retainer.
* **Why a Hybrid (One-Off + Optional Retainer) Model Works Best:**
  * **One-Off Fee:** Small retail shop owners prefer predictable upfront costs for straightforward automation scripts. A one-off fee covers building the script, configuring their Gmail App Password, and setting up the 6:00 PM automated scheduler on their shop PC.
  * **Optional Monthly Retainer:** POS CSV formats change, email passwords expire, and shop owners often request tweaks (e.g., adding M-Pesa vs. cash breakdowns or weekly summaries). A low monthly retainer covers monitoring, troubleshooting, and minor feature updates without charging per support call.
