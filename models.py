# -*- coding: utf-8 -*-
"""
ماژول محاسبات - فرمول‌های دقیق مطابق فایل اکسل
"""

def calculate_all_excel_fields(transaction_type, weight, spot_price,
                                fee_buy_percent, fee_sell_percent, profit_fee_percent,
                                ref_spot_buy=None, ref_spot_sell=None):
    """
    محاسبه تمام فیلدهای مشتق شده بر اساس فرمول‌های اکسل
    پارامترها:
        transaction_type: (فروش ویترین، خرید ویترین، تبدیل، خرید آبشده، فروش آبشده)
        weight: مقدار (گرم)
        spot_price: قیمت مظنه (تومان)
        fee_buy_percent: اجرت خرید (%) – ممکن است توسط کاربر وارد شود یا محاسبه گردد
        fee_sell_percent: اجرت فروش (%)
        profit_fee_percent: سود اجرت (%)
        ref_spot_buy: مظنه مرجع برای خرید (از آخرین معامله خرید ویترین)
        ref_spot_sell: مظنه مرجع برای فروش (از آخرین معامله فروش ویترین)
    بازگشت: دیکشنری شامل:
        price_per_gram, total_price, item_profit, transaction_profit
    """
    # ثابت تبدیل اونس به گرم (هر اونس = 4.3317 گرم طلا)
    OUNCE_TO_GRAM = 4.3317

    # محاسبه قیمت گرم پایه از مظنه
    if spot_price > 0:
        base_price_per_gram = spot_price / OUNCE_TO_GRAM
    else:
        base_price_per_gram = 0

    # مقداردهی اولیه
    price_per_gram = base_price_per_gram
    total_price = weight * price_per_gram
    item_profit = 0.0
    transaction_profit = 0.0

    # =====================================================
    # فرمول‌ها بر اساس نوع معامله (مطابق اکسل)
    # =====================================================
    if transaction_type == "فروش ویترین":
        # اجرت فروش (%) = ((قیمت گرم / (مظنه/4.3317)) - 1) * 100
        if spot_price > 0:
            fee_sell_percent = ((price_per_gram / (spot_price / OUNCE_TO_GRAM)) - 1) * 100
        # سود اجرت (%) = اجرت فروش - اجرت خرید (اجرت خرید معمولاً 0)
        profit_fee_percent = fee_sell_percent - fee_buy_percent
        # سود/زیان به تفکیک = (سود اجرت% / 100) * وزن
        item_profit = (profit_fee_percent / 100) * weight
        # سود/زیان این معامله (همان item_profit یا طبق منطق دیگر)
        transaction_profit = item_profit

    elif transaction_type == "خرید ویترین":
        # اجرت خرید (%) = ((قیمت گرم / (مظنه/4.3317)) - 1) * 100
        if spot_price > 0:
            fee_buy_percent = ((price_per_gram / (spot_price / OUNCE_TO_GRAM)) - 1) * 100
        # سود اجرت (%) = اجرت فروش (0) - اجرت خرید = -fee_buy_percent? ولی در اکسل G3-F3
        profit_fee_percent = fee_sell_percent - fee_buy_percent
        # سود/زیان به تفکیک = ((سود اجرت% / 100) * وزن) + (((مظنه مرجع فروش - مظنه فعلی) / مظنه مرجع) * وزن)
        item_profit = (profit_fee_percent / 100) * weight
        if ref_spot_sell is not None and ref_spot_sell > 0:
            item_profit += ((ref_spot_sell - spot_price) / ref_spot_sell) * weight
        transaction_profit = item_profit

    elif transaction_type == "تبدیل":
        # قیمت کل = (مقدار * قیمت گرم) (که همان total_price است)
        # سود/زیان به تفکیک = قیمت کل - (مقدار * ...) طبق فرمول: =K4-E4
        item_profit = total_price - weight  # در اکسل K4 - E4 (E4 وزن است؟ بله)
        transaction_profit = item_profit

    elif transaction_type == "خرید آبشده":
        # مقدار = قیمت کل / قیمت گرم (در اکسل E5 = K5/J5)
        # قیمت گرم = مظنه / 4.3317
        price_per_gram = spot_price / OUNCE_TO_GRAM
        total_price = weight * price_per_gram
        # سود/زیان به تفکیک = ((مظنه مرجع فروش - مظنه فعلی) / مظنه مرجع) * وزن
        if ref_spot_sell is not None and ref_spot_sell > 0:
            item_profit = ((ref_spot_sell - spot_price) / ref_spot_sell) * weight
        transaction_profit = item_profit

    elif transaction_type == "فروش آبشده":
        # قیمت گرم = مظنه / 4.3317
        price_per_gram = spot_price / OUNCE_TO_GRAM
        total_price = weight * price_per_gram
        # سود/زیان به تفکیک = ((مظنه فعلی - مظنه مرجع خرید) / مظنه مرجع) * وزن
        if ref_spot_buy is not None and ref_spot_buy > 0:
            item_profit = ((spot_price - ref_spot_buy) / ref_spot_buy) * weight
        transaction_profit = item_profit

    # گرد کردن مقادیر
    return {
        'price_per_gram': round(price_per_gram, 2),
        'total_price': round(total_price, 2),
        'item_profit': round(item_profit, 2),
        'transaction_profit': round(transaction_profit, 2)
    }


def calculate_conversion(weight_paid, weight_received):
    """محاسبه اجرت و سود برای معامله تبدیل"""
    if weight_paid <= 0:
        return {'fee': 0.0, 'profit': 0.0}
    fee = ((weight_received - weight_paid) / weight_paid) * 100
    profit = weight_received - weight_paid
    return {'fee': fee, 'profit': profit}