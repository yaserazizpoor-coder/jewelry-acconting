# -*- coding: utf-8 -*-
import customtkinter as ctk
from database import init_db
from frames import (RegistrationFrame, SearchFrame, LedgerFrame,
                    OpenTradesFrame, AbshodehFrame, BalanceFrame, PiggyFrame, ExportFrame)
from ui_theme import fa, COLORS, FONT_TITLE, FONT_BODY_B, FONT_SMALL, FONT_FAMILY
from settings_dialog import SettingsDialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(fa("نرم‌افزار مدیریت معاملات طلا — تاریخ شمسی"))
        self.geometry("1180x760")
        self.minsize(980, 660)
        self.configure(fg_color=COLORS["bg"])

        init_db()

        # ----------------------------------------------------------------
        # هدر بالای صفحه
        # ----------------------------------------------------------------
        self.header = ctk.CTkFrame(self, height=72, corner_radius=0, fg_color=COLORS["surface"])
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)

        # لوگو/عنوان سمت راست
        brand = ctk.CTkFrame(self.header, fg_color="transparent")
        brand.pack(side="right", padx=20, pady=10)
        ctk.CTkLabel(brand, text="◆", font=(FONT_FAMILY, 26, "bold"),
                     text_color=COLORS["gold"]).pack(side="right", padx=(0, 10))
        title_box = ctk.CTkFrame(brand, fg_color="transparent")
        title_box.pack(side="right")
        ctk.CTkLabel(title_box, text=fa("مدیریت معاملات طلا"),
                     font=(FONT_FAMILY, 18, "bold"), text_color=COLORS["text"],
                     anchor="e").pack(anchor="e")
        ctk.CTkLabel(title_box, text=fa("نسخهٔ شمسی"),
                     font=FONT_SMALL, text_color=COLORS["text_muted"],
                     anchor="e").pack(anchor="e")

        # دکمه‌های ناوبری سمت چپ هدر
        self.nav = ctk.CTkFrame(self.header, fg_color="transparent")
        self.nav.pack(side="left", padx=12, pady=14)

        self.settings_btn = ctk.CTkButton(
            self.header, text=fa("\u062a\u0646\u0638\u06cc\u0645\u0627\u062a"), command=self.show_settings,
            font=FONT_BODY_B, width=95, height=38, corner_radius=10,
            fg_color=COLORS["surface_2"], text_color=COLORS["gold"],
            hover_color=COLORS["surface_3"],
        )
        self.settings_btn.pack(side="left", padx=(0, 12), pady=14)

        self.nav_buttons = {}
        self._add_nav("register", "ثبت معامله", self.show_registration)
        self._add_nav("search", "جست‌وجو", self.show_search)
        self._add_nav("ledger", "حساب دفتری", self.show_ledger)
        self._add_nav("open", "معاملات باز", self.show_open)
        self._add_nav("abshodeh", "معاملات آبشده", self.show_abshodeh)
        self._add_nav("balance", "بیلان", self.show_balance)
        self._add_nav("piggy", "قلک طلا", self.show_piggy)
        self._add_nav("export", "\u062e\u0631\u0648\u062c\u06cc", self.show_export)

        # خط جداکنندهٔ ظریف زیر هدر
        ctk.CTkFrame(self, height=2, fg_color=COLORS["gold"], corner_radius=0).pack(fill="x")

        # ----------------------------------------------------------------
        # محتوای اصلی
        # ----------------------------------------------------------------
        self.main_container = ctk.CTkFrame(self, fg_color=COLORS["bg"])
        self.main_container.pack(side="top", fill="both", expand=True, padx=16, pady=16)

        self.registration_frame = RegistrationFrame(self.main_container, self)
        self.search_frame = SearchFrame(self.main_container, self)
        self.ledger_frame = LedgerFrame(self.main_container, self)
        self.open_frame = OpenTradesFrame(self.main_container, self)
        self.abshodeh_frame = AbshodehFrame(self.main_container, self)
        self.balance_frame = BalanceFrame(self.main_container, self)
        self.piggy_frame = PiggyFrame(self.main_container, self)
        self.export_frame = ExportFrame(self.main_container, self)

        self.all_frames = [
            self.registration_frame, self.search_frame, self.ledger_frame,
            self.open_frame, self.abshodeh_frame, self.balance_frame, self.piggy_frame, self.export_frame,
        ]

        self.show_registration()

    def _add_nav(self, key, text, command):
        btn = ctk.CTkButton(
            self.nav, text=fa(text), command=command,
            font=FONT_BODY_B, width=115, height=40, corner_radius=10,
            fg_color="transparent", text_color=COLORS["text_muted"],
            hover_color=COLORS["surface_2"],
        )
        btn.pack(side="left", padx=3)
        self.nav_buttons[key] = btn

    def _set_active(self, active_key):
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(fg_color=COLORS["gold"], text_color=COLORS["bg"],
                              hover_color=COLORS["gold_hover"])
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text_muted"],
                              hover_color=COLORS["surface_2"])

    def _hide_all(self):
        for f in self.all_frames:
            f.pack_forget()

    # ---------------------------------------------------------------- views
    def show_registration(self):
        self._set_active("register")
        self._hide_all()
        self.registration_frame.pack(fill="both", expand=True)

    def show_search(self):
        self._set_active("search")
        self._hide_all()
        self.search_frame.refresh()
        self.search_frame.pack(fill="both", expand=True)

    def show_ledger(self):
        self._set_active("ledger")
        self._hide_all()
        self.ledger_frame.refresh()
        self.ledger_frame.pack(fill="both", expand=True)

    def show_open(self):
        self._set_active("open")
        self._hide_all()
        self.open_frame.refresh()
        self.open_frame.pack(fill="both", expand=True)

    def show_abshodeh(self):
        self._set_active("abshodeh")
        self._hide_all()
        self.abshodeh_frame.refresh()
        self.abshodeh_frame.pack(fill="both", expand=True)

    def show_balance(self):
        self._set_active("balance")
        self._hide_all()
        self.balance_frame.refresh()
        self.balance_frame.pack(fill="both", expand=True)

    def show_piggy(self):
        self._set_active("piggy")
        self._hide_all()
        self.piggy_frame.refresh()
        self.piggy_frame.pack(fill="both", expand=True)

    def show_export(self):
        self._set_active("export")
        self._hide_all()
        self.export_frame.refresh()
        self.export_frame.pack(fill="both", expand=True)

    def show_settings(self):
        SettingsDialog(self)

    # ---------------------------------------------------------------- refresh
    def refresh_search_frame(self):
        self.search_frame.refresh()

    def refresh_ledger_frame(self):
        self.ledger_frame.refresh()

    def refresh_all(self):
        """به‌روزرسانی همهٔ بخش‌ها پس از ثبت یا ویرایش معامله."""
        self.search_frame.refresh()
        self.ledger_frame.refresh()
        self.open_frame.refresh()
        self.abshodeh_frame.refresh()
        self.balance_frame.refresh()
        self.export_frame.refresh()


if __name__ == "__main__":
    app = App()
    app.mainloop()
