# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter.messagebox as msgbox
from tkinter import filedialog
from database import get_all_transactions, get_setting, set_setting
from export_utils import export_transactions
from ui_theme import fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B, FONT_SMALL, FONT_FAMILY


class ExportFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.app = app
        self.format_var = ctk.StringVar(value=get_setting("default_export_format", "Excel"))
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("خروجی معاملات"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("دریافت خروجی از همه معاملات ثبت‌شده"), font=FONT_BODY,
                     text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        panel = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                             border_width=1, border_color=COLORS["border"])
        panel.pack(fill="x", padx=4, pady=(0, 12))

        ctk.CTkLabel(panel, text=fa("فرمت خروجی:"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right", padx=(16, 8), pady=16)
        self.format_menu = ctk.CTkOptionMenu(panel, values=["Excel", "CSV", "PDF"],
                                             variable=self.format_var, width=150,
                                             fg_color=COLORS["surface_2"], button_color=COLORS["gold_dark"],
                                             button_hover_color=COLORS["gold"], font=FONT_BODY)
        self.format_menu.pack(side="right", padx=8, pady=16)
        ctk.CTkButton(panel, text=fa("گرفتن خروجی"), command=self.export_all,
                      width=140, height=38, corner_radius=10, font=FONT_BODY_B,
                      fg_color=COLORS["gold"], text_color=COLORS["bg"],
                      hover_color=COLORS["gold_hover"]).pack(side="right", padx=8, pady=16)

        self.summary = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                                    border_width=1, border_color=COLORS["border"])
        self.summary.pack(fill="x", padx=4)
        self.count_label = ctk.CTkLabel(self.summary, text="", font=(FONT_FAMILY, 28, "bold"),
                                        text_color=COLORS["gold"], anchor="e")
        self.count_label.pack(anchor="e", padx=20, pady=(18, 2))
        ctk.CTkLabel(self.summary, text=fa("تعداد معاملات آماده خروجی"), font=FONT_SMALL,
                     text_color=COLORS["text_muted"], anchor="e").pack(anchor="e", padx=20, pady=(0, 18))

    def refresh(self):
        self.count_label.configure(text=f"{len(get_all_transactions()):,}")
        self.format_var.set(get_setting("default_export_format", self.format_var.get()))

    def export_all(self):
        fmt = self.format_var.get()
        set_setting("default_export_format", fmt)
        ext = {"Excel": ".xlsx", "CSV": ".csv", "PDF": ".pdf"}[fmt]
        filetypes = {"Excel": [("Excel", "*.xlsx")], "CSV": [("CSV", "*.csv")], "PDF": [("PDF", "*.pdf")]}[fmt]
        path = filedialog.asksaveasfilename(title=fa("ذخیره خروجی"), defaultextension=ext,
                                            initialfile=f"gold_transactions{ext}", filetypes=filetypes)
        if not path:
            return
        try:
            export_transactions(path, fmt)
            msgbox.showinfo(fa("خروجی آماده شد"), fa(f"فایل خروجی ذخیره شد:\n{path}"))
        except Exception as exc:
            msgbox.showerror(fa("خطا"), fa(f"خروجی‌گیری انجام نشد:\n{exc}"))
