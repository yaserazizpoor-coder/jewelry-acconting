# -*- coding: utf-8 -*-
# تعیین encoding UTF-8

import customtkinter as ctk
from tkinter import ttk
from database import get_abshodeh_transactions, COL
# وارد کردن تابع دریافت معاملات آبشده و دیکشنری اندیس ستون‌ها
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B, FONT_FAMILY)


class AbshodehFrame(ctk.CTkFrame):
    """معاملات آبشده: نمایش همهٔ خرید آبشده و فروش آبشده‌ها با جزئیات."""
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.app = app
        self.create_widgets()
        self.refresh()

    def _style_tree(self):
        # تنظیم استایل جدول
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Absh.Treeview", background=COLORS["surface"],
                        fieldbackground=COLORS["surface"], foreground=COLORS["text"],
                        rowheight=34, borderwidth=0, font=(FONT_FAMILY, 12))
        style.configure("Absh.Treeview.Heading", background=COLORS["surface_3"],
                        foreground=COLORS["gold"], relief="flat",
                        font=(FONT_FAMILY, 12, "bold"), padding=(6, 8))
        style.map("Absh.Treeview", background=[("selected", COLORS["gold_dark"])],
                  foreground=[("selected", COLORS["text"])])

    def create_widgets(self):
        self._style_tree()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("معاملات آبشده"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("همهٔ خرید آبشده و فروش آبشده‌های ثبت‌شده"),
                     font=FONT_BODY, text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        # کارت خلاصه
        summary = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=12,
                               border_width=1, border_color=COLORS["border"])
        summary.pack(fill="x", padx=4, pady=(0, 10))
        self.summary_label = ctk.CTkLabel(summary, text="", font=FONT_BODY_B,
                                          text_color=COLORS["text"], anchor="e")
        self.summary_label.pack(anchor="e", padx=16, pady=10)

        table_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                                  border_width=1, border_color=COLORS["border"])
        table_card.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        columns = ("id", "date", "name", "type", "weight", "spot", "final", "profit")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings",
                                 height=14, style="Absh.Treeview")
        headings = {"id": "شناسه", "date": "تاریخ", "name": "مشتری", "type": "نوع",
                    "weight": "وزن محاسبه‌شده", "spot": "مظنه", "final": "قیمت نهایی",
                    "profit": "سود/زیان"}
        for col, text in headings.items():
            self.tree.heading(col, text=fa(text))
        widths = {"id": 55, "date": 100, "name": 120, "type": 110,
                  "weight": 120, "spot": 110, "final": 120, "profit": 110}
        for col in columns:
            self.tree.column(col, width=widths[col], anchor="center")

        self.tree.tag_configure("even", background=COLORS["surface"])
        self.tree.tag_configure("odd", background=COLORS["surface_2"])

        scrollbar = ctk.CTkScrollbar(table_card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=10)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=10)

    def _f(self, v):
        # تبدیل مقدار به float با مدیریت None
        try:
            return float(v) if v is not None else 0.0
        except (ValueError, TypeError):
            return 0.0

    def refresh(self):
        # بارگذاری و نمایش معاملات آبشده
        for r in self.tree.get_children():
            self.tree.delete(r)
        rows = get_abshodeh_transactions()
        buy_count = sell_count = 0
        for i, t in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            ttype = t[COL["transaction_type"]]
            if ttype == "خرید آبشده":
                buy_count += 1
            else:
                sell_count += 1
            self.tree.insert("", "end", tags=(tag,), values=(
                t[COL["id"]], t[COL["date"]], fa(t[COL["customer_name"]] or ""),
                fa(ttype), f"{self._f(t[COL['weight']]):.3f}",
                f"{self._f(t[COL['spot_price']]):,.0f}",
                f"{self._f(t[COL['final_price']]):,.0f}",
                f"{self._f(t[COL['transaction_profit']]):,.2f}",
            ))
        self.summary_label.configure(text=fa(
            f"تعداد کل: {len(rows)}    خرید آبشده: {buy_count}    فروش آبشده: {sell_count}"))