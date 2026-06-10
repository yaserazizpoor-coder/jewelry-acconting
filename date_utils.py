# -*- coding: utf-8 -*-
"""
ماژول توابع کمکی برای تاریخ شمسی (جلالی)
"""

import jdatetime
import re

def get_today_shamsi():
    """بازگرداندن تاریخ امروز به صورت شمسی با فرمت YYYY-MM-DD"""
    return jdatetime.date.today().strftime("%Y-%m-%d")

def is_valid_shamsi_date(date_str):
    """
    بررسی معتبر بودن یک رشته تاریخ شمسی با فرمت YYYY-MM-DD
    ورودی: '1403-01-31'
    خروجی: True/False
    """
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    if not re.match(pattern, date_str):
        return False
    try:
        year, month, day = map(int, date_str.split('-'))
        jdatetime.date(year, month, day)
        return True
    except (ValueError, jdatetime.JalaliDateError):
        return False

def format_shamsi_for_display(date_str):
    """فرمت نمایشی تاریخ شمسی (همان ورودی را برمی‌گرداند، فقط برای یکدستی)"""
    if is_valid_shamsi_date(date_str):
        return date_str
    return get_today_shamsi()


# ---------------------------------------------------------------------------
# بازه‌های زمانی برای بخش بیلان (روزانه / هفتگی / ماهانه / سالانه)
# همهٔ خروجی‌ها رشتهٔ شمسی YYYY-MM-DD هستند تا مستقیم با ستون date مقایسه شوند.
# ---------------------------------------------------------------------------
def get_period_range(period):
    """
    بازگرداندن (start_date, end_date) به صورت رشتهٔ شمسی برای بازهٔ خواسته‌شده.
    period یکی از: 'daily', 'weekly', 'monthly', 'yearly'
    پایان بازه همیشه «امروز» است.
    """
    today = jdatetime.date.today()

    if period == "daily":
        start = today
    elif period == "weekly":
        # هفتهٔ شمسی از شنبه شروع می‌شود. jdatetime: شنبه = 0
        start = today - jdatetime.timedelta(days=today.weekday())
    elif period == "monthly":
        start = jdatetime.date(today.year, today.month, 1)
    elif period == "yearly":
        start = jdatetime.date(today.year, 1, 1)
    else:
        start = today

    return start.strftime("%Y-%m-%d"), today.strftime("%Y-%m-%d")


PERIOD_LABELS = {
    "daily": "روزانه",
    "weekly": "هفتگی",
    "monthly": "ماهانه",
    "yearly": "سالانه",
}
