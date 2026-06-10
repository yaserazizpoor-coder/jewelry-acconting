# -*- coding: utf-8 -*-
# تعیین encoding UTF-8 برای پشتیبانی از فارسی

import uuid
import json
# وارد کردن ماژول uuid برای تولید شناسه یکتای گروه
import customtkinter as ctk
# وارد کردن customtkinter برای ویجت‌های مدرن
import tkinter.messagebox as msgbox
# وارد کردن ماژول پیام‌های جعبه‌ای tkinter
from database import (insert_transaction, get_cumulative_profit,
                      get_last_transaction_by_type, get_last_sell_customer_name,
                      get_bool_setting, get_setting, set_setting)
# وارد کردن توابع دیتابیسی مورد نیاز
from models import calculate_conversion
# وارد کردن تابع محاسبه تبدیل از مدل‌ها
from date_utils import get_today_shamsi, is_valid_shamsi_date
# وارد کردن توابع تاریخ شمسی
from datetime import datetime
# وارد کردن datetime برای ثبت زمان
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_SUBTITLE, FONT_BODY,
                      FONT_BODY_B, FONT_SMALL, FONT_NUM, FONT_FAMILY, RADIUS)
# وارد کردن توابع و ثابت‌های ظاهر و زبان

# --------------------------------------------------------------------------
# ردیف معامله
# --------------------------------------------------------------------------
class TransactionRow(ctk.CTkFrame):
    # کلاس برای هر ردیف معامله در فرم ثبت
    def __init__(self, parent, transaction_type, app, delete_callback):
        # سازنده کلاس
        super().__init__(parent, fg_color=COLORS["surface"], corner_radius=12,
                         border_width=1, border_color=COLORS["border"])
        # فراخوانی سازنده والد با تنظیمات ظاهری (پس‌زمینه سطح، حاشیه و گوشه گرد)
        self.parent = parent
        # نگهداری مرجع والد
        self.transaction_type = transaction_type
        # نوع معامله (مثلاً "فروش ویترین")
        self.app = app
        # ارجاع به شیء اصلی برنامه
        self.delete_callback = delete_callback
        # تابع حذف این ردیف

        # متغیرهای خام (مقادیر عددی واقعی)
        self.customer_var = ctk.StringVar()
        # متغیر رشته‌ای برای نام مشتری
        self.description_var = ctk.StringVar()
        # متغیر رشته‌ای برای شرح طلا
        self.weight_raw = 0.0
        # وزن خام (عدد)
        self.spot_raw = 0.0
        # مظنه خام (عدد)
        self.final_price_raw = 0.0
        # قیمت نهایی خام (عدد)
        self.weight_paid_raw = 0.0
        # وزن پرداختی خام (برای تبدیل)
        self.weight_received_raw = 0.0
        # وزن دریافتی خام (برای تبدیل)

        # متغیرهای نمایشی ورودی (برای اتصال به Entry)
        self.weight_var = ctk.StringVar(value="0")
        # وزن نمایشی (رشته فرمت شده)
        self.spot_var = ctk.StringVar(value="0")
        # مظنه نمایشی
        self.final_price_var = ctk.StringVar(value="0")
        # قیمت نهایی نمایشی
        self.weight_paid_var = ctk.StringVar(value="0")
        # وزن پرداختی نمایشی
        self.weight_received_var = ctk.StringVar(value="0")
        # وزن دریافتی نمایشی

        # متغیرهای نمایشی خروجی (فیلدهای محاسبه شده)
        self.fee_var = ctk.StringVar(value="0.00")
        # اجرت (درصد)
        self.profit_fee_var = ctk.StringVar(value="0.00")
        # سود اجرت (درصد)
        self.price_per_gram_var = ctk.StringVar(value="0.00")
        # قیمت هر گرم (تومان)
        self.profit_var = ctk.StringVar(value="0.00")
        # سود/زیان این ردیف
        self.calculated_weight_var = ctk.StringVar(value="0.00")
        # وزن محاسبه شده (برای آبشده)

        self.create_widgets()
        # ساخت ویجت‌های گرافیکی این ردیف
        self.setup_events()
        # تنظیم رویدادهای مربوط به تغییر مقادیر

    # ---- helpers -------------------------------------------------
    def format_number(self, value):
        # فرمت کردن عدد با جداکننده هزارگان و اعشار
        try:
            if isinstance(value, str):
                value = value.replace(',', '')
                # حذف کاماهای قبلی اگر وجود داشت
            num = float(value)
            # تبدیل به عدد اعشاری
            return f"{num:,.0f}" if num == int(num) else f"{num:,.2f}"
            # اگر عدد صحیح است بدون اعشار نمایش بده، در غیر این صورت دو رقم اعشار
        except Exception:
            return "0"
            # در صورت خطا، "0" برگردان

    def parse_number(self, formatted_str):
        # تبدیل رشته فرمت شده به عدد float
        try:
            return float(formatted_str.replace(',', ''))
            # حذف کاماها و تبدیل به float
        except Exception:
            return 0.0
            # در صورت خطا، 0.0 برگردان

    def on_focus_in(self, event, var, entry_widget):
        # رویداد کلیک روی فیلد ورودی: کل متن انتخاب شود
        entry_widget.select_range(0, 'end')
        # انتخاب همه متن
        entry_widget.icursor('end')
        # قرار دادن مکان‌نما در انتها

    def on_focus_out(self, event, var, entry_widget, is_float=True):
        # رویداد خروج از فیلد: اعمال فرمت و محاسبه مجدد
        current = entry_widget.get()
        # دریافت متن فعلی
        if is_float:
            num = self.parse_number(current)
            # تبدیل به عدد
            formatted = self.format_number(num)
            # فرمت کردن مجدد
            if formatted != current:
                entry_widget.delete(0, 'end')
                entry_widget.insert(0, formatted)
                # در صورت نیاز، متن را با فرمت جدید جایگزین کن
            if var == self.weight_var:
                self.weight_raw = num
            elif var == self.spot_var:
                self.spot_raw = num
            elif var == self.final_price_var:
                self.final_price_raw = num
            elif var == self.weight_paid_var:
                self.weight_paid_raw = num
            elif var == self.weight_received_var:
                self.weight_received_raw = num
            # به‌روزرسانی متغیرهای خام
            self.calculate()
            # اجرای محاسبات مجدد

    # ---- ویجت‌ها ------------------------------------------------
    def _entry(self, parent, var, placeholder, width=90):
        # ساخت یک Entry با تنظیمات یکسان
        e = ctk.CTkEntry(parent, textvariable=var, width=width, height=34,
                         placeholder_text=placeholder, justify="right",
                         fg_color=COLORS["input_bg"],
                         border_color=COLORS["border"],
                         font=(FONT_FAMILY, 12))
        return e

    def _output_label(self, parent, var, width=80):
        # ساخت یک برچسب خروجی (خواندنی) با پس‌زمینه تیره
        return ctk.CTkLabel(parent, textvariable=var, width=width, height=30,
                            fg_color=COLORS["surface_2"], corner_radius=8,
                            anchor="center", font=(FONT_FAMILY, 12, "bold"),
                            text_color=COLORS["text"])

    def create_widgets(self):
        # ایجاد تمام ویجت‌های این ردیف
        fee_label_text = "اجرت خرید" if self.transaction_type == "خرید ویترین" else "اجرت فروش"
        # متن برچسب اجرت بسته به نوع معامله
        show_fee_columns = self.transaction_type not in ["خرید آبشده", "فروش آبشده"]
        # آیا ستون‌های اجرت و سود اجرت نمایش داده شوند؟ (برای آبشده نه)

        # ردیف اول: برچسب‌ها
        lbl_style = {"font": (FONT_FAMILY, 9), "text_color": COLORS["text_muted"]}
        # استایل برچسب‌ها

        ctk.CTkLabel(self, text=fa("نوع"), **lbl_style).grid(row=0, column=0, padx=2, pady=(6, 0), sticky="s")
        # برچسب "نوع"
        ctk.CTkLabel(self, text=fa("خریدار/فروشنده"), **lbl_style).grid(row=0, column=1, padx=2, pady=(6, 0), sticky="s")
        ctk.CTkLabel(self, text=fa("شرح طلا"), **lbl_style).grid(row=0, column=2, padx=2, pady=(6, 0), sticky="s")
        # برچسب‌های ثابت

        # برچسب‌های متغیر بر اساس نوع معامله
        if self.transaction_type == "تبدیل":
            ctk.CTkLabel(self, text=fa("وزن پرداختی"), **lbl_style).grid(row=0, column=3, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("وزن دریافتی"), **lbl_style).grid(row=0, column=4, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("اجرت تبدیل"), **lbl_style).grid(row=0, column=5, padx=2, pady=(6, 0), sticky="s")
        elif self.transaction_type in ["خرید آبشده", "فروش آبشده"]:
            ctk.CTkLabel(self, text=fa("مظنه (تومان)"), **lbl_style).grid(row=0, column=3, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("قیمت نهایی"), **lbl_style).grid(row=0, column=4, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("وزن محاسبه‌شده"), **lbl_style).grid(row=0, column=5, padx=2, pady=(6, 0), sticky="s")
        else:
            ctk.CTkLabel(self, text=fa("وزن (گرم)"), **lbl_style).grid(row=0, column=3, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("مظنه (تومان)"), **lbl_style).grid(row=0, column=4, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("قیمت نهایی"), **lbl_style).grid(row=0, column=5, padx=2, pady=(6, 0), sticky="s")

        if show_fee_columns:
            ctk.CTkLabel(self, text=fa(fee_label_text), **lbl_style).grid(row=0, column=6, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text=fa("سود اجرت"), **lbl_style).grid(row=0, column=7, padx=2, pady=(6, 0), sticky="s")
        else:
            ctk.CTkLabel(self, text="", **lbl_style).grid(row=0, column=6, padx=2, pady=(6, 0), sticky="s")
            ctk.CTkLabel(self, text="", **lbl_style).grid(row=0, column=7, padx=2, pady=(6, 0), sticky="s")

        ctk.CTkLabel(self, text=fa("قیمت به گرم"), **lbl_style).grid(row=0, column=8, padx=2, pady=(6, 0), sticky="s")
        ctk.CTkLabel(self, text=fa("سود/زیان"), **lbl_style).grid(row=0, column=9, padx=2, pady=(6, 0), sticky="s")
        ctk.CTkLabel(self, text="", **lbl_style).grid(row=0, column=10, padx=2, pady=(6, 0), sticky="s")
        # برچسب خالی برای ستون دکمه حذف

        # ---- ردیف دوم: ورودی‌ها ----
        # نوع معامله (برچسب رنگی)
        type_colors = {
            "فروش ویترین": COLORS["green"], "خرید ویترین": COLORS["blue"],
            "تبدیل": COLORS["gold"], "خرید آبشده": "#6366f1",
            "فروش آبشده": "#ec4899",
        }
        # دیکشنری رنگ برای هر نوع معامله
        tc = type_colors.get(self.transaction_type, COLORS["gold"])
        ctk.CTkLabel(self, text=fa(self.transaction_type), width=80, height=34,
                     anchor="center", fg_color=tc, text_color="white",
                     corner_radius=8, font=(FONT_FAMILY, 11, "bold")
                     ).grid(row=1, column=0, padx=3, pady=(0, 6), sticky="ew")
        # نمایش نوع معامله با پس‌زمینه رنگی

        # نام مشتری
        self.customer_entry = self._entry(self, self.customer_var, fa("نام"), 100)
        self.customer_entry.grid(row=1, column=1, padx=3, pady=(0, 6))
        self.customer_entry.bind("<FocusIn>", lambda e: self.customer_entry.select_range(0, 'end'))
        # با کلیک، کل متن انتخاب شود

        # شرح طلا
        self.desc_entry = self._entry(self, self.description_var, fa("شرح طلا"), 100)
        self.desc_entry.grid(row=1, column=2, padx=3, pady=(0, 6))
        self.desc_entry.bind("<FocusIn>", lambda e: self.desc_entry.select_range(0, 'end'))

        # ورودی‌های متغیر بر اساس نوع
        if self.transaction_type == "تبدیل":
            self.weight_paid_entry = self._entry(self, self.weight_paid_var, fa("وزن پرداختی"), 80)
            self.weight_paid_entry.grid(row=1, column=3, padx=3, pady=(0, 6))
            self.weight_paid_entry.bind("<FocusIn>", lambda e: self.weight_paid_entry.select_range(0, 'end'))
            self.weight_paid_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.weight_paid_var, self.weight_paid_entry, True))
            self.weight_received_entry = self._entry(self, self.weight_received_var, fa("وزن دریافتی"), 80)
            self.weight_received_entry.grid(row=1, column=4, padx=3, pady=(0, 6))
            self.weight_received_entry.bind("<FocusIn>", lambda e: self.weight_received_entry.select_range(0, 'end'))
            self.weight_received_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.weight_received_var, self.weight_received_entry, True))
            self.fee_label = self._output_label(self, self.fee_var, 70)
            self.fee_label.grid(row=1, column=5, padx=3, pady=(0, 6))
        elif self.transaction_type in ["خرید آبشده", "فروش آبشده"]:
            self.spot_entry = self._entry(self, self.spot_var, fa("مظنه"), 100)
            self.spot_entry.grid(row=1, column=3, padx=3, pady=(0, 6))
            self.spot_entry.bind("<FocusIn>", lambda e: self.spot_entry.select_range(0, 'end'))
            self.spot_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.spot_var, self.spot_entry, True))
            self.final_price_entry = self._entry(self, self.final_price_var, fa("قیمت نهایی"), 100)
            self.final_price_entry.grid(row=1, column=4, padx=3, pady=(0, 6))
            self.final_price_entry.bind("<FocusIn>", lambda e: self.final_price_entry.select_range(0, 'end'))
            self.final_price_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.final_price_var, self.final_price_entry, True))
            self.calculated_weight_label = self._output_label(self, self.calculated_weight_var, 80)
            self.calculated_weight_label.grid(row=1, column=5, padx=3, pady=(0, 6))
        else:
            self.weight_entry = self._entry(self, self.weight_var, fa("وزن"), 80)
            self.weight_entry.grid(row=1, column=3, padx=3, pady=(0, 6))
            self.weight_entry.bind("<FocusIn>", lambda e: self.weight_entry.select_range(0, 'end'))
            self.weight_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.weight_var, self.weight_entry, True))
            self.spot_entry = self._entry(self, self.spot_var, fa("مظنه"), 100)
            self.spot_entry.grid(row=1, column=4, padx=3, pady=(0, 6))
            self.spot_entry.bind("<FocusIn>", lambda e: self.spot_entry.select_range(0, 'end'))
            self.spot_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.spot_var, self.spot_entry, True))
            self.final_price_entry = self._entry(self, self.final_price_var, fa("قیمت نهایی"), 100)
            self.final_price_entry.grid(row=1, column=5, padx=3, pady=(0, 6))
            self.final_price_entry.bind("<FocusIn>", lambda e: self.final_price_entry.select_range(0, 'end'))
            self.final_price_entry.bind("<FocusOut>", lambda e: self.on_focus_out(e, self.final_price_var, self.final_price_entry, True))

        # ستون‌های اجرت و سود اجرت (در صورت نیاز)
        if show_fee_columns:
            self.fee_label = self._output_label(self, self.fee_var, 70)
            self.fee_label.grid(row=1, column=6, padx=3, pady=(0, 6))
            self.profit_fee_label = self._output_label(self, self.profit_fee_var, 70)
            self.profit_fee_label.grid(row=1, column=7, padx=3, pady=(0, 6))
        else:
            ctk.CTkLabel(self, text="", width=70).grid(row=1, column=6)
            ctk.CTkLabel(self, text="", width=70).grid(row=1, column=7)

        # قیمت به گرم و سود/زیان
        self._output_label(self, self.price_per_gram_var, 80).grid(row=1, column=8, padx=3, pady=(0, 6))
        self._output_label(self, self.profit_var, 80).grid(row=1, column=9, padx=3, pady=(0, 6))

        # دکمه حذف
        del_btn = ctk.CTkButton(self, text="✖", width=34, height=34, corner_radius=8,
                                command=self.delete_row, fg_color=COLORS["red"],
                                hover_color=COLORS["red_hover"],
                                font=(FONT_FAMILY, 14, "bold"))
        del_btn.grid(row=1, column=10, padx=3, pady=(0, 6))

        # تنظیم وزن ستون‌ها برای گسترش یکنواخت
        for col in range(11):
            self.columnconfigure(col, weight=1)

    def setup_events(self):
        # تنظیم ردیابی تغییرات متغیرها برای محاسبه خودکار
        if self.transaction_type == "تبدیل":
            self.weight_paid_var.trace_add('write', lambda *a: self.calculate())
            self.weight_received_var.trace_add('write', lambda *a: self.calculate())
        elif self.transaction_type in ["خرید آبشده", "فروش آبشده"]:
            self.spot_var.trace_add('write', lambda *a: self.calculate())
            self.final_price_var.trace_add('write', lambda *a: self.calculate())
        else:
            self.weight_var.trace_add('write', lambda *a: self.calculate())
            self.spot_var.trace_add('write', lambda *a: self.calculate())
            self.final_price_var.trace_add('write', lambda *a: self.calculate())
        # هر بار که متغیر تغییر کند، تابع calculate فراخوانی می‌شود

    # ---- محاسبات (بدون تغییر) ----
    def calculate(self):
        # انجام محاسبات بر اساس نوع معامله و مقادیر ورودی
        try:
            if self.transaction_type == "تبدیل":
                weight_paid = self.parse_number(self.weight_paid_var.get())
                weight_received = self.parse_number(self.weight_received_var.get())
                if weight_paid <= 0 or weight_received <= 0:
                    self.reset_display()
                    return
                calc = calculate_conversion(weight_paid, weight_received)
                self.fee_var.set(f"{calc['fee']:,.2f}")
                self.profit_fee_var.set("0.00")
                self.price_per_gram_var.set("0.00")
                self.profit_var.set(f"{calc['profit']:,.2f}")
                self.calculated_result = {
                    'price_per_gram': 0,
                    'transaction_profit': calc['profit'],
                    'item_profit': calc['profit'],
                    'weight': None
                }
                return

            if self.transaction_type == "خرید آبشده":
                spot = self.parse_number(self.spot_var.get())
                final_price = self.parse_number(self.final_price_var.get())
                if spot <= 0 or final_price <= 0:
                    self.reset_display()
                    self.calculated_weight_var.set("0.00")
                    return
                price_per_gram = spot / 4.3317
                weight_calc = final_price / price_per_gram
                self.price_per_gram_var.set(f"{price_per_gram:,.2f}")
                self.calculated_weight_var.set(f"{weight_calc:,.3f}")
                last_sell = get_last_transaction_by_type("فروش ویترین")
                if last_sell is not None:
                    prev_spot = last_sell[0]
                    profit = ((prev_spot - spot) / prev_spot) * weight_calc
                else:
                    profit = 0.0
                self.profit_var.set(f"{profit:,.2f}")
                self.calculated_result = {
                    'price_per_gram': price_per_gram,
                    'transaction_profit': profit,
                    'item_profit': profit,
                    'weight': weight_calc
                }
                return

            if self.transaction_type == "فروش آبشده":
                spot = self.parse_number(self.spot_var.get())
                final_price = self.parse_number(self.final_price_var.get())
                if spot <= 0 or final_price <= 0:
                    self.reset_display()
                    self.calculated_weight_var.set("0.00")
                    return
                price_per_gram = spot / 4.3317
                weight_calc = final_price / price_per_gram
                self.price_per_gram_var.set(f"{price_per_gram:,.2f}")
                self.calculated_weight_var.set(f"{weight_calc:,.3f}")
                last_buy = get_last_transaction_by_type("خرید ویترین")
                if last_buy is not None:
                    prev_spot_buy = last_buy[0]
                    profit = ((spot - prev_spot_buy) / prev_spot_buy) * weight_calc
                else:
                    profit = 0.0
                self.profit_var.set(f"{profit:,.2f}")
                self.calculated_result = {
                    'price_per_gram': price_per_gram,
                    'transaction_profit': profit,
                    'item_profit': profit,
                    'weight': weight_calc
                }
                return

            if self.transaction_type == "فروش ویترین":
                w = self.parse_number(self.weight_var.get())      #وزن
                s = self.parse_number(self.spot_var.get())     #اونس
                f = self.parse_number(self.final_price_var.get())     #قیمت نهایی
                if w <= 0 or s <= 0 or f <= 0:
                    self.reset_display()
                    return
                price_per_gram = (f / w)    #قیمت به گرم
                base_spot = s / 4.3317
                fee = ((price_per_gram / base_spot) - 1) * 100
                profit_fee = fee
                profit = (profit_fee / 100) * w
                self.update_display(price_per_gram, fee, profit_fee, profit)
                return

            if self.transaction_type == "خرید ویترین":
                w = self.parse_number(self.weight_var.get())   #وزن
                s = self.parse_number(self.spot_var.get())     #انس
                f = self.parse_number(self.final_price_var.get())      #قیمت نهایی
                if w <= 0 or s <= 0 or f <= 0:
                    self.reset_display()
                    return
                price_per_gram = f / w #قیمت هر گرم
                base_spot = s / 4.3317 #قیمت طلای خالص
                fee = ((price_per_gram / base_spot) - 1) * 100
                profit_fee = fee
                last_sell = get_last_transaction_by_type("فروش ویترین")
                if last_sell:
                    prev_spot = last_sell[0]
                    profit = ((profit_fee / 100) * w) + (((prev_spot - s) / prev_spot) * w)
                else:
                    profit = (profit_fee / 100) * w
                self.update_display(price_per_gram, fee, profit_fee, profit)
                return

        except Exception as e:
            print("خطا در محاسبه:", e)
            # در صورت بروز خطا، پیام چاپ می‌شود (برای اشکال‌زدایی)

    def reset_display(self):
        # تنظیم مجدد فیلدهای خروجی به صفر
        self.fee_var.set("0.00")
        self.profit_fee_var.set("0.00")
        self.price_per_gram_var.set("0.00")
        self.profit_var.set("0.00")
        if hasattr(self, 'calculated_weight_var'):
            self.calculated_weight_var.set("0.00")

    def update_display(self, price_per_gram, fee, profit_fee, transaction_profit):
        # به‌روزرسانی برچسب‌های خروجی با مقادیر محاسبه شده
        self.price_per_gram_var.set(f"{price_per_gram:,.2f}")
        self.fee_var.set(f"{fee:,.2f}")
        self.profit_fee_var.set(f"{profit_fee:,.2f}")
        self.profit_var.set(f"{transaction_profit:,.2f}")
        self.calculated_result = {
            'price_per_gram': price_per_gram,
            'transaction_profit': transaction_profit,
            'item_profit': transaction_profit,
            'weight': self.parse_number(self.weight_var.get()) if self.transaction_type not in ["خرید آبشده", "فروش آبشده"] else None
        }

    def delete_row(self):
        # حذف این ردیف با فراخوانی تابع回调
        self.delete_callback(self)

    # ---- قیمت نهایی این ردیف برای بررسی برابری مبلغ (تبدیل کنار گذاشته می‌شود) ----
    def get_final_price(self):
        if self.transaction_type == "تبدیل":
            return 0.0
        return self.parse_number(self.final_price_var.get())

    def get_balance_side(self):
        """'buy' برای خریدها، 'sell' برای فروش‌ها، None برای تبدیل."""
        if self.transaction_type in ("خرید ویترین", "خرید آبشده"):
            return "buy"
        if self.transaction_type in ("فروش ویترین", "فروش آبشده"):
            return "sell"
        return None

    # ---- ساخت رکورد برای ذخیره (با group_id و وضعیت) ----
    def get_record(self, date_str, timestamp, group_id, status="complete"):
        # ساخت تاپل رکورد متناسب با نوع معامله برای درج در دیتابیس
        if self.transaction_type == "تبدیل":
            paid = self.parse_number(self.weight_paid_var.get())
            received = self.parse_number(self.weight_received_var.get())
            profit = float(self.profit_var.get().replace(',', '')) if self.profit_var.get() else 0
            fee = float(self.fee_var.get().replace(',', '')) if self.fee_var.get() else 0
            return (
                date_str, self.transaction_type, self.customer_var.get().strip(),
                self.description_var.get().strip(), None, paid, received,
                None, None, fee, 0.0, 0.0, profit, profit, timestamp,
                group_id, status
            )
        elif self.transaction_type in ["خرید آبشده", "فروش آبشده"]:
            spot = self.parse_number(self.spot_var.get())
            final_price = self.parse_number(self.final_price_var.get())
            if hasattr(self, 'calculated_result'):
                res = self.calculated_result
                price_per_gram = res['price_per_gram']
                profit = res['transaction_profit']
                weight_calc = res['weight']
            else:
                price_per_gram = 0
                profit = 0
                weight_calc = 0
            return (
                date_str, self.transaction_type, self.customer_var.get().strip(),
                self.description_var.get().strip(), weight_calc, None, None,
                spot, final_price, 0.0, 0.0, price_per_gram, profit, profit, timestamp,
                group_id, status
            )
        else:
            w = self.parse_number(self.weight_var.get())
            s = self.parse_number(self.spot_var.get())
            f = self.parse_number(self.final_price_var.get())
            res = getattr(self, 'calculated_result', {'price_per_gram': 0, 'transaction_profit': 0, 'item_profit': 0})
            fee = float(self.fee_var.get().replace(',', '')) if self.fee_var.get() else 0
            profit_fee = float(self.profit_fee_var.get().replace(',', '')) if self.profit_fee_var.get() else 0
            return (
                date_str, self.transaction_type, self.customer_var.get().strip(),
                self.description_var.get().strip(), w, None, None, s, f,
                fee, profit_fee, res['price_per_gram'], res['item_profit'], res['transaction_profit'], timestamp,
                group_id, status
            )


# --------------------------------------------------------------------------
# فریم ثبت معاملات
# --------------------------------------------------------------------------
class RegistrationFrame(ctk.CTkFrame):
    # فریم اصلی صفحه ثبت معامله
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.app = app
        self.rows = []
        # لیست ردیف‌های معامله
        self.create_widgets()
        self.update_cumulative_display()
        # نمایش سود تجمعی

    def get_last_sell_customer_from_rows(self):
        # از بین ردیف‌های فعلی، آخرین فروش ویترین را پیدا کرده و نام مشتری آن را برگردان
        for row in reversed(self.rows):
            if row.transaction_type == "فروش ویترین":
                name = row.customer_var.get().strip()
                if name:
                    return name
        return None

    def create_widgets(self):
        # ساخت ویجت‌های فریم ثبت
        # سرتیتر
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 8))
        ctk.CTkLabel(header, text=fa("ثبت معاملات طلا"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        # عنوان

        # تاریخ
        date_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=12,
                                 border_width=1, border_color=COLORS["border"])
        date_card.pack(fill="x", padx=4, pady=(0, 8))
        ctk.CTkLabel(date_card, text=fa("تاریخ (شمسی):"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right", padx=(16, 8), pady=10)
        self.date_entry = ctk.CTkEntry(date_card, width=160, height=36, justify="right",
                                       fg_color=COLORS["input_bg"],
                                       border_color=COLORS["border"],
                                       font=(FONT_FAMILY, 14, "bold"))
        self.date_entry.insert(0, get_today_shamsi())
        # مقدار پیش‌فرض تاریخ امروز
        self.date_entry.pack(side="right", padx=8, pady=10)
        self.date_entry.bind("<FocusIn>", lambda e: self.date_entry.select_range(0, 'end'))
        self.date_entry.bind("<FocusOut>", lambda e: self.schedule_autosave_draft())

        # دکمه‌های نوع معامله
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=4, pady=(0, 8))

        types_cfg = [
            ("فروش ویترین", COLORS["green"], COLORS["green_hover"]),
            ("خرید ویترین", COLORS["blue"], COLORS["blue_hover"]),
            ("تبدیل", COLORS["gold"], COLORS["gold_hover"]),
            ("خرید آبشده", "#6366f1", "#818cf8"),
            ("فروش آبشده", "#ec4899", "#f472b6"),
        ]
        for text, color, hover in types_cfg:
            btn = ctk.CTkButton(btn_frame, text=fa(text), width=130, height=36,
                                corner_radius=10, font=FONT_BODY_B,
                                fg_color=color, hover_color=hover,
                                text_color="white",
                                command=lambda t=text: self.add_row(t))
            btn.pack(side="left", padx=4, pady=4)
            # با کلیک روی دکمه، ردیف جدیدی از آن نوع اضافه می‌شود

        # لیست ردیف‌ها در یک ناحیه قابل اسکرول
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["surface_3"],
            scrollbar_button_hover_color=COLORS["gold"],
            label_text=fa("لیست معاملات"), label_fg_color=COLORS["surface"],
            label_text_color=COLORS["text_muted"],
            label_font=FONT_BODY_B)
        self.scroll_frame.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        # دکمه ثبت همه معاملات
        self.save_all_btn = ctk.CTkButton(
            self, text=fa("ثبت همه معاملات"), command=self.save_all_transactions,
            fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
            text_color="white", height=46, corner_radius=12,
            font=(FONT_FAMILY, 14, "bold"))
        self.save_all_btn.pack(fill="x", padx=4, pady=(0, 8))

        # نمایش سود/زیان تجمعی
        cumulative = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=12,
                                  border_width=1, border_color=COLORS["border"])
        cumulative.pack(fill="x", padx=4, pady=(0, 4))
        ctk.CTkLabel(cumulative, text=fa("سود/زیان کلی تجمعی:"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right", padx=16, pady=10)
        self.cumulative_label = ctk.CTkLabel(
            cumulative, text="0.00", font=(FONT_FAMILY, 16, "bold"),
            text_color=COLORS["gold"], width=180, anchor="center",
            fg_color=COLORS["surface_2"], corner_radius=8)
        self.cumulative_label.pack(side="right", padx=8, pady=10)

    def add_row(self, transaction_type, save_draft=True):
        # افزودن ردیف جدید از نوع داده شده
        row = TransactionRow(self.scroll_frame, transaction_type, self.app, self.delete_row)
        row.pack(fill="x", pady=6, padx=6)
        # اگر نوع خرید ویترین است و نام مشتری از آخرین فروش قابل دریافت است، تنظیم کن
        if transaction_type == "خرید ویترین":
            cust = self.get_last_sell_customer_from_rows()
            if not cust:
                cust = get_last_sell_customer_name()
            if cust:
                row.customer_var.set(cust)
        self.rows.append(row)
        self._watch_row_for_autosave(row)
        if save_draft:
            self.schedule_autosave_draft()

    def delete_row(self, row):
        # حذف ردیف از لیست و از صفحه
        if row in self.rows:
            self.rows.remove(row)
            row.destroy()
            self.schedule_autosave_draft()

    def update_cumulative_display(self):
        # به‌روزرسانی برچسب سود تجمعی
        total = get_cumulative_profit()
        color = COLORS["profit"] if total >= 0 else COLORS["loss"]
        self.cumulative_label.configure(text=f"{total:,.2f}", text_color=color)


    def _watch_row_for_autosave(self, row):
        watched = [row.customer_var, row.description_var, row.weight_var, row.spot_var,
                   row.final_price_var, row.weight_paid_var, row.weight_received_var]
        for var in watched:
            var.trace_add('write', lambda *a: self.schedule_autosave_draft())

    def schedule_autosave_draft(self):
        if self._loading_draft or not get_bool_setting("autosave_enabled", False):
            return
        if hasattr(self, '_autosave_job'):
            try:
                self.after_cancel(self._autosave_job)
            except Exception:
                pass
        self._autosave_job = self.after(600, self.save_autosave_draft)

    def save_autosave_draft(self):
        if not get_bool_setting("autosave_enabled", False):
            return
        rows = []
        for row in self.rows:
            rows.append({
                "transaction_type": row.transaction_type,
                "customer": row.customer_var.get(),
                "description": row.description_var.get(),
                "weight": row.weight_var.get(),
                "spot": row.spot_var.get(),
                "final_price": row.final_price_var.get(),
                "weight_paid": row.weight_paid_var.get(),
                "weight_received": row.weight_received_var.get(),
            })
        draft = {"date": self.date_entry.get().strip(), "rows": rows}
        set_setting("registration_autosave_draft", json.dumps(draft, ensure_ascii=False))

    def load_autosave_draft(self):
        if not get_bool_setting("autosave_enabled", False):
            return
        raw = get_setting("registration_autosave_draft", "")
        if not raw:
            return
        try:
            draft = json.loads(raw)
        except Exception:
            return
        rows = draft.get("rows") or []
        if not rows:
            return
        self._loading_draft = True
        try:
            self.date_entry.delete(0, 'end')
            self.date_entry.insert(0, draft.get("date") or get_today_shamsi())
            for item in rows:
                self.add_row(item.get("transaction_type", "???? ??????"), save_draft=False)
                row = self.rows[-1]
                row.customer_var.set(item.get("customer", ""))
                row.description_var.set(item.get("description", ""))
                row.weight_var.set(item.get("weight", "0"))
                row.spot_var.set(item.get("spot", "0"))
                row.final_price_var.set(item.get("final_price", "0"))
                row.weight_paid_var.set(item.get("weight_paid", "0"))
                row.weight_received_var.set(item.get("weight_received", "0"))
                row.calculate()
        finally:
            self._loading_draft = False

    def save_all_transactions(self):
        # ذخیره تمام ردیف‌ها به عنوان یک گروه
        date_str = self.date_entry.get().strip()
        if not is_valid_shamsi_date(date_str):
            msgbox.showerror(fa("خطا"), fa("تاریخ نامعتبر"))
            return
        if not self.rows:
            msgbox.showwarning(fa("اخطار"), fa("هیچ معامله‌ای وجود ندارد"))
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # ---- اعتبارسنجی همهٔ ردیف‌ها پیش از ذخیره ----
        for row in self.rows:
            if not row.customer_var.get().strip():
                msgbox.showerror(fa("خطا"), fa("نام خریدار/فروشنده را وارد کنید"))
                return
            if row.transaction_type == "تبدیل":
                if row.parse_number(row.weight_paid_var.get()) <= 0 or row.parse_number(row.weight_received_var.get()) <= 0:
                    msgbox.showerror(fa("خطا"), fa("وزن پرداختی و دریافتی باید مثبت باشند"))
                    return
            elif row.transaction_type in ["خرید آبشده", "فروش آبشده"]:
                if row.parse_number(row.spot_var.get()) <= 0 or row.parse_number(row.final_price_var.get()) <= 0:
                    msgbox.showerror(fa("خطا"), fa("مظنه و قیمت نهایی باید مثبت باشند"))
                    return
            else:
                if row.parse_number(row.weight_var.get()) <= 0 or row.parse_number(row.spot_var.get()) <= 0 or row.parse_number(row.final_price_var.get()) <= 0:
                    msgbox.showerror(fa("خطا"), fa("وزن، مظنه و قیمت نهایی باید مثبت باشند"))
                    return

        # ---- بررسی برابری مبلغ نهایی خرید و فروش (تبدیل کنار گذاشته می‌شود) ----
        buy_total = sum(r.get_final_price() for r in self.rows if r.get_balance_side() == "buy")
        sell_total = sum(r.get_final_price() for r in self.rows if r.get_balance_side() == "sell")
        has_priceable = any(r.get_balance_side() is not None for r in self.rows)
        status = "complete"

        if has_priceable and abs(buy_total - sell_total) >= 1:
            diff = abs(buy_total - sell_total)
            answer = msgbox.askyesno(
                fa("مبلغ نهایی برابر نیست"),
                fa(f"مبلغ نهایی خرید و فروش برابر نیست.\n"
                   f"جمع خرید: {buy_total:,.0f}\n"
                   f"جمع فروش: {sell_total:,.0f}\n"
                   f"اختلاف: {diff:,.0f}\n\n"
                   f"آیا این معامله به حساب دفتری منتقل شود تا بعداً تکمیل گردد؟")
            )
            if not answer:
                return
            status = "incomplete"

        # ---- ذخیره به‌صورت یک گروه ----
        group_id = uuid.uuid4().hex
        # تولید شناسه یکتای گروه
        success = 0
        for row in self.rows:
            insert_transaction(row.get_record(date_str, timestamp, group_id, status))
            success += 1

        if status == "incomplete":
            msgbox.showinfo(fa("ثبت ناقص"),
                            fa(f"{success} ردیف ثبت و به حساب دفتری منتقل شد"))
        else:
            msgbox.showinfo(fa("موفق"), fa(f"{success} معامله ثبت شد"))

        # پاک کردن همه ردیف‌ها
        for row in self.rows[:]:
            self.delete_row(row)
        self.update_cumulative_display()
        set_setting("registration_autosave_draft", "")
        self.app.refresh_all()
        # به‌روزرسانی دیگر بخش‌های برنامه