# -*- coding: utf-8 -*-
# تعیین encoding UTF-8 برای پشتیبانی از فارسی

import customtkinter as ctk
import tkinter.messagebox as msgbox
# وارد کردن customtkinter برای ویجت‌های مدرن
from tkinter import ttk
# وارد کردن ttk برای جدول (Treeview)
from database import get_all_transactions, search_transactions
from .ledger import LedgerEditDialog
# وارد کردن توابع دیتابیسی برای دریافت همه معاملات و جستجو
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B,
                      FONT_SMALL, FONT_FAMILY)
# وارد کردن توابع و ثابت‌های ظاهر و زبان


class SearchFrame(ctk.CTkFrame):
    # کلاس فریم جستجوی معاملات
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        # فراخوانی سازنده والد با پس‌زمینه اصلی
        self.app = app
        # نگهداری ارجاع به برنامه اصلی
        self._row_groups = {}
        self.create_widgets()
        # ساخت ویجت‌ها
        self.load_all_transactions()
        # بارگذاری همه معاملات در ابتدا

    # ------------------------------------------------------------------ style
    def _style_tree(self):
        # تنظیم استایل جدول (Treeview)
        style = ttk.Style()
        try:
            style.theme_use("clam")
            # استفاده از تم clam برای قابلیت سفارشی‌سازی بیشتر
        except Exception:
            pass
        style.configure(
            "Gold.Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=34,
            borderwidth=0,
            font=(FONT_FAMILY, 12),
        )
        # تنظیم ظاهر ردیف‌های جدول
        style.configure(
            "Gold.Treeview.Heading",
            background=COLORS["surface_3"],
            foreground=COLORS["gold"],
            relief="flat",
            font=(FONT_FAMILY, 12, "bold"),
            padding=(6, 8),
        )
        # تنظیم ظاهر هدر جدول
        style.map("Gold.Treeview.Heading",
                  background=[("active", COLORS["surface_2"])])
        style.map("Gold.Treeview",
                  background=[("selected", COLORS["gold_dark"])],
                  foreground=[("selected", COLORS["text"])])
        # تغییر رنگ هنگام انتخاب ردیف

    def create_widgets(self):
        # ساخت ویجت‌های فریم جستجو
        self._style_tree()
        # اعمال استایل

        # سرتیتر
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("جست‌وجوی معاملات"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("جست‌وجو در تاریخ، نام، شرح طلا، نوع معامله و اعداد"),
                     font=FONT_BODY, text_color=COLORS["text_muted"],
                     anchor="e").pack(anchor="e")

        # نوار جست‌وجو
        bar = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                           border_width=1, border_color=COLORS["border"])
        bar.pack(fill="x", padx=4, pady=(0, 14))

        ctk.CTkLabel(bar, text=fa("جست‌وجو:"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right", padx=(16, 8), pady=12)
        self.search_entry = ctk.CTkEntry(
            bar, width=240, height=38, justify="right",
            placeholder_text=fa("هر کلمه (تاریخ، نام، شرح، عدد)…"),
            fg_color=COLORS["input_bg"], border_color=COLORS["border"],
            font=(FONT_FAMILY, 13))
        self.search_entry.pack(side="right", padx=8, pady=12)
        self.search_entry.bind("<Return>", lambda e: self.search())
        # با فشردن Enter جستجو انجام شود

        self.search_btn = ctk.CTkButton(
            bar, text=fa("جست‌وجو"), command=self.search, width=110, height=38,
            corner_radius=10, font=FONT_BODY_B, fg_color=COLORS["gold"],
            text_color=COLORS["bg"], hover_color=COLORS["gold_hover"])
        self.search_btn.pack(side="right", padx=8, pady=12)

        self.reset_btn = ctk.CTkButton(
            bar, text=fa("نمایش همه"), command=self.load_all_transactions,
            width=110, height=38, corner_radius=10, font=FONT_BODY_B,
            fg_color="transparent", border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_muted"], hover_color=COLORS["surface_2"])
        self.reset_btn.pack(side="right", padx=8, pady=12)

        self.edit_btn = ctk.CTkButton(
            bar, text=fa("\u0648\u06cc\u0631\u0627\u06cc\u0634"), command=self.edit_selected,
            width=95, height=38, corner_radius=10, font=FONT_BODY_B,
            fg_color=COLORS["blue"], text_color="white", hover_color=COLORS["blue_hover"])
        self.edit_btn.pack(side="right", padx=8, pady=12)

        # جدول نمایش نتایج
        table_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                                  border_width=1, border_color=COLORS["border"])
        table_card.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        columns = ("id", "date", "customer", "type", "weight", "spot", "final", "profit_loss")
        # ستون‌های جدول
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings",
                                 height=15, style="Gold.Treeview")

        headings = {
            "id": "شناسه", "date": "تاریخ (شمسی)", "customer": "مشتری",
            "type": "نوع معامله", "weight": "وزن", "spot": "مظنه",
            "final": "قیمت نهایی", "profit_loss": "سود/زیان",
        }
        for col, text in headings.items():
            self.tree.heading(col, text=fa(text))
            # تنظیم عنوان ستون‌ها با متن فارسی

        widths = {"id": 60, "date": 110, "customer": 130, "type": 110,
                  "weight": 90, "spot": 110, "final": 120, "profit_loss": 110}
        for col in columns:
            self.tree.column(col, width=widths[col], anchor="center")
            # تنظیم عرض و تراز هر ستون

        # رنگ‌آمیزی یک‌درمیان ردیف‌ها
        self.tree.tag_configure("even", background=COLORS["surface"])
        self.tree.tag_configure("odd", background=COLORS["surface_2"])

        scrollbar = ctk.CTkScrollbar(table_card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=10)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=10)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

    def safe_float(self, value):
        # تبدیل مقدار به float با مدیریت خطا
        if value is None:
            return 0.0
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0

    def _clear_tree(self):
        # پاک کردن همه ردیف‌های جدول
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._row_groups = {}

    def _populate_tree(self, transactions):
        """پر کردن جدول مطابق ساختار واقعی جدول دیتابیس:
        (id, date, transaction_type, customer_name, gold_description, weight,
         weight_paid, weight_received, spot_price, final_price, fee, profit_fee,
         price_per_gram, item_profit, transaction_profit, timestamp)
        """
        for i, trans in enumerate(transactions):
            weight = self.safe_float(trans[5])       # اندیس 5: weight
            spot = self.safe_float(trans[8])         # اندیس 8: spot_price
            final = self.safe_float(trans[9])        # اندیس 9: final_price
            profit_loss = self.safe_float(trans[14]) # اندیس 14: transaction_profit
            tag = "even" if i % 2 == 0 else "odd"
            # تعیین برچسب زوج یا فرد برای رنگ متناوب

            iid = self.tree.insert("", "end", tags=(tag,), values=(
                trans[0],                 # id
                trans[1],                 # date (شمسی)
                fa(trans[3] or ""),       # customer_name
                fa(trans[2] or ""),       # transaction_type
                f"{weight:.2f}",
                f"{spot:,.0f}",
                f"{final:,.0f}",
                f"{profit_loss:,.2f}",
            ))
            self._row_groups[iid] = trans[16]

    def load_all_transactions(self):
        # بارگذاری همه معاملات در جدول
        self._clear_tree()
        transactions = get_all_transactions()
        self._populate_tree(transactions)
        self.search_entry.delete(0, 'end')
        # پاک کردن عبارت جستجو

    def search(self):
        # انجام جستجو بر اساس عبارت وارد شده
        term = self.search_entry.get().strip()
        if not term:
            self.load_all_transactions()
            return
        self._clear_tree()
        results = search_transactions(term)
        self._populate_tree(results)

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            msgbox.showinfo(fa("\u0631\u0627\u0647\u0646\u0645\u0627"), fa("\u06cc\u06a9 \u0645\u0639\u0627\u0645\u0644\u0647 \u0631\u0627 \u0627\u0646\u062a\u062e\u0627\u0628 \u06a9\u0646\u06cc\u062f"))
            return
        group_id = self._row_groups.get(sel[0])
        if group_id:
            LedgerEditDialog(self, group_id, self.app)

    def refresh(self):
        # به‌روزرسانی (بارگذاری مجدد همه)
        self.load_all_transactions()