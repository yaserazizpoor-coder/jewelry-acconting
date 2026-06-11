# -*- coding: utf-8 -*-
# تعیین encoding UTF-8

import customtkinter as ctk
from tkinter import ttk
from database import get_open_trade_groups
# تابع دریافت گروه‌های معاملات باز
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B, FONT_FAMILY)


class OpenTradesFrame(ctk.CTkFrame):
    """معاملات باز: معاملاتی که هیچ خرید/فروش آبشده‌ای برایشان ثبت نشده (بجز تبدیل)."""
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
        style.configure("Open.Treeview", background=COLORS["surface"],
                        fieldbackground=COLORS["surface"], foreground=COLORS["text"],
                        rowheight=34, borderwidth=0, font=(FONT_FAMILY, 12))
        style.configure("Open.Treeview.Heading", background=COLORS["surface_3"],
                        foreground=COLORS["gold"], relief="flat",
                        font=(FONT_FAMILY, 12, "bold"), padding=(6, 8))
        style.map("Open.Treeview", background=[("selected", COLORS["gold_dark"])],
                  foreground=[("selected", COLORS["text"])])

    def create_widgets(self):
        self._style_tree()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("معاملات باز"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("معاملاتی که هنوز آبشده برایشان ثبت نشده است (بجز تبدیل)"),
                     font=FONT_BODY, text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        table_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                                  border_width=1, border_color=COLORS["border"])
        table_card.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        columns = ("date", "name", "types", "buy", "sell", "status")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings",
                                 height=15, style="Open.Treeview")
        headings = {"date": "تاریخ", "name": "مشتری", "types": "اقلام معامله",
                    "buy": "جمع خرید", "sell": "جمع فروش", "status": "وضعیت"}
        for col, text in headings.items():
            self.tree.heading(col, text=fa(text))
        widths = {"date": 100, "name": 130, "types": 280, "buy": 130, "sell": 130, "status": 110}
        for col in columns:
            self.tree.column(col, width=widths[col], anchor="center")

        self.tree.tag_configure("even", background=COLORS["surface"])
        self.tree.tag_configure("odd", background=COLORS["surface_2"])

        scrollbar = ctk.CTkScrollbar(table_card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=10)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=10)

    def refresh(self):
        # به‌روزرسانی لیست معاملات باز
        for r in self.tree.get_children():
            self.tree.delete(r)
        groups = get_open_trade_groups()
        for i, g in enumerate(groups):
            tag = "even" if i % 2 == 0 else "odd"
            types_text = "، ".join(fa(t) for t in g["types"])
            status_text = "ناقص" if g["status"] == "incomplete" else "بدون آبشده"
            self.tree.insert("", "end", tags=(tag,), values=(
                g["date"], fa(g["name"]), types_text,
                f"{g['buy_total']:,.0f}", f"{g['sell_total']:,.0f}", fa(status_text),
            ))