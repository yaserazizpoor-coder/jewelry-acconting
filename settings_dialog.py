# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter.messagebox as msgbox
from database import get_bool_setting, set_bool_setting, get_setting, set_setting
from ui_theme import fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B, FONT_SMALL, FONT_FAMILY


class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title(fa("تنظیمات"))
        self.geometry("520x430")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.transient(parent)
        self.after(100, self.lift)

        self.autosave_var = ctk.BooleanVar(value=get_bool_setting("autosave_enabled", False))
        self.confirm_incomplete_var = ctk.BooleanVar(value=get_bool_setting("confirm_incomplete_trades", True))
        self.default_export_var = ctk.StringVar(value=get_setting("default_export_format", "Excel"))
        self.create_widgets()

    def create_widgets(self):
        ctk.CTkLabel(self, text=fa("تنظیمات نرم‌افزار"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(fill="x", padx=22, pady=(20, 4))
        ctk.CTkLabel(self, text=fa("گزینه‌های عمومی، ثبت معامله و خروجی‌گیری"), font=FONT_BODY,
                     text_color=COLORS["text_muted"], anchor="e").pack(fill="x", padx=22, pady=(0, 14))

        card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                            border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        self._switch_row(card, "اتو سیو", "روشن/خاموش کردن ذخیره خودکار برای توسعه‌های بعدی", self.autosave_var, 0)
        self._switch_row(card, "تایید معامله ناقص", "قبل از ارسال معامله نامتوازن به حساب دفتری سوال بپرسد", self.confirm_incomplete_var, 1)

        fmt = ctk.CTkFrame(card, fg_color="transparent")
        fmt.grid(row=2, column=0, sticky="ew", padx=14, pady=12)
        ctk.CTkLabel(fmt, text=fa("فرمت پیش‌فرض خروجی"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right")
        self.format_menu = ctk.CTkOptionMenu(fmt, values=["Excel", "CSV", "PDF"],
                                             variable=self.default_export_var, width=140,
                                             fg_color=COLORS["surface_2"], button_color=COLORS["gold_dark"],
                                             button_hover_color=COLORS["gold"], font=FONT_BODY)
        self.format_menu.pack(side="left")
        card.columnconfigure(0, weight=1)

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=(0, 16))
        ctk.CTkButton(btns, text=fa("ذخیره"), command=self.save, width=110, height=38,
                      corner_radius=10, font=FONT_BODY_B, fg_color=COLORS["gold"],
                      text_color=COLORS["bg"], hover_color=COLORS["gold_hover"]).pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("بستن"), command=self.destroy, width=90, height=38,
                      corner_radius=10, font=FONT_BODY_B, fg_color="transparent",
                      border_width=1, border_color=COLORS["border"],
                      text_color=COLORS["text_muted"], hover_color=COLORS["surface_2"]).pack(side="right", padx=4)

    def _switch_row(self, parent, title, subtitle, var, row):
        box = ctk.CTkFrame(parent, fg_color=COLORS["surface_2"], corner_radius=10)
        box.grid(row=row, column=0, sticky="ew", padx=14, pady=(14 if row == 0 else 0, 10))
        text_box = ctk.CTkFrame(box, fg_color="transparent")
        text_box.pack(side="right", fill="x", expand=True, padx=12, pady=10)
        ctk.CTkLabel(text_box, text=fa(title), font=FONT_BODY_B,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(text_box, text=fa(subtitle), font=FONT_SMALL,
                     text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")
        ctk.CTkSwitch(box, text="", variable=var, width=48, progress_color=COLORS["gold"],
                      button_color=COLORS["text"], fg_color=COLORS["border"]).pack(side="left", padx=12)

    def save(self):
        set_bool_setting("autosave_enabled", self.autosave_var.get())
        set_bool_setting("confirm_incomplete_trades", self.confirm_incomplete_var.get())
        set_setting("default_export_format", self.default_export_var.get())
        msgbox.showinfo(fa("ذخیره شد"), fa("تنظیمات ذخیره شد"))
        self.destroy()
