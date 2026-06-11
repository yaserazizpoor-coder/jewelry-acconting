# -*- coding: utf-8 -*-
# تعیین encoding UTF-8

import customtkinter as ctk
from database import (get_profit_in_range, get_transactions_in_range,
                      get_cumulative_profit, COL)
from date_utils import get_period_range, PERIOD_LABELS
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_BODY, FONT_BODY_B,
                      FONT_SMALL, FONT_FAMILY)


class StatCard(ctk.CTkFrame):
    # کارت آمار برای نمایش اعداد
    def __init__(self, parent, icon, title, accent=None):
        super().__init__(parent, fg_color=COLORS["surface"], corner_radius=14,
                         border_width=1, border_color=COLORS["border"])
        accent = accent or COLORS["gold"]
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(16, 4))
        ctk.CTkLabel(top, text=icon, font=(FONT_FAMILY, 22), text_color=accent).pack(side="right")
        # آیکون
        ctk.CTkLabel(top, text=fa(title), font=FONT_SMALL,
                     text_color=COLORS["text_muted"], anchor="e").pack(side="right", padx=(0, 8))
        self.value_label = ctk.CTkLabel(self, text="—", font=(FONT_FAMILY, 22, "bold"),
                                        text_color=COLORS["text"], anchor="e")
        self.value_label.pack(fill="x", padx=18, pady=(0, 16))

    def set_value(self, text, color=None):
        self.value_label.configure(text=text)
        if color:
            self.value_label.configure(text_color=color)


class BalanceFrame(ctk.CTkFrame):
    """بیلان: محاسبهٔ سود به‌صورت روزانه / هفتگی / ماهانه / سالانه."""
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.app = app
        self.period = "daily"
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("بیلان (محاسبهٔ سود)"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("سود معاملات را در بازه‌های مختلف زمانی محاسبه کنید"),
                     font=FONT_BODY, text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        # انتخاب بازه
        period_bar = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=12,
                                  border_width=1, border_color=COLORS["border"])
        period_bar.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(period_bar, text=fa("بازهٔ زمانی:"), font=FONT_BODY_B,
                     text_color=COLORS["text"]).pack(side="right", padx=(16, 8), pady=12)

        self.period_buttons = {}
        for key in ("daily", "weekly", "monthly", "yearly"):
            btn = ctk.CTkButton(period_bar, text=fa(PERIOD_LABELS[key]),
                                width=110, height=36, corner_radius=10, font=FONT_BODY_B,
                                command=lambda k=key: self.set_period(k))
            btn.pack(side="right", padx=4, pady=10)
            self.period_buttons[key] = btn

        # کارت بزرگ سود بازه
        self.profit_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=16,
                                        border_width=1, border_color=COLORS["border"])
        self.profit_card.pack(fill="x", padx=4, pady=(0, 14))
        self.period_title = ctk.CTkLabel(self.profit_card, text="", font=FONT_BODY,
                                         text_color=COLORS["text_muted"], anchor="e")
        self.period_title.pack(anchor="e", padx=24, pady=(18, 2))
        self.period_profit_label = ctk.CTkLabel(self.profit_card, text="0",
                                                font=(FONT_FAMILY, 34, "bold"),
                                                text_color=COLORS["gold"], anchor="e")
        self.period_profit_label.pack(anchor="e", padx=24, pady=(0, 6))
        self.range_label = ctk.CTkLabel(self.profit_card, text="", font=FONT_SMALL,
                                        text_color=COLORS["text_muted"], anchor="e")
        self.range_label.pack(anchor="e", padx=24, pady=(0, 18))

        # کارت‌های آماری بازه
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=4)
        for i in range(4):
            grid.columnconfigure(i, weight=1, uniform="stat")
        self.count_card = StatCard(grid, "▤", "تعداد معاملات بازه", COLORS["blue"])
        self.buy_card = StatCard(grid, "▼", "معاملات خرید", COLORS["green"])
        self.sell_card = StatCard(grid, "▲", "معاملات فروش", COLORS["red"])
        self.total_card = StatCard(grid, "◆", "سود کلی (همهٔ زمان‌ها)", COLORS["gold"])
        self.count_card.grid(row=0, column=3, sticky="nsew", padx=6)
        self.buy_card.grid(row=0, column=2, sticky="nsew", padx=6)
        self.sell_card.grid(row=0, column=1, sticky="nsew", padx=6)
        self.total_card.grid(row=0, column=0, sticky="nsew", padx=6)

    def set_period(self, period):
        self.period = period
        self.refresh()

    def _update_period_buttons(self):
        # تغییر ظاهر دکمه فعال
        for key, btn in self.period_buttons.items():
            if key == self.period:
                btn.configure(fg_color=COLORS["gold"], text_color=COLORS["bg"],
                              hover_color=COLORS["gold_hover"])
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text_muted"],
                              hover_color=COLORS["surface_2"])

    def refresh(self):
        self._update_period_buttons()
        start, end = get_period_range(self.period)
        profit = get_profit_in_range(start, end)
        rows = get_transactions_in_range(start, end)

        buy_count = sum(1 for t in rows if t[COL["transaction_type"]] and "خرید" in t[COL["transaction_type"]])
        sell_count = sum(1 for t in rows if t[COL["transaction_type"]] and "فروش" in t[COL["transaction_type"]])

        color = COLORS["profit"] if profit >= 0 else COLORS["loss"]
        self.period_title.configure(text=fa(f"سود {PERIOD_LABELS[self.period]} (تومان)"))
        self.period_profit_label.configure(text=f"{profit:,.0f}", text_color=color)
        self.range_label.configure(text=fa(f"از {start} تا {end}"))

        self.count_card.set_value(f"{len(rows):,}")
        self.buy_card.set_value(f"{buy_count:,}")
        self.sell_card.set_value(f"{sell_count:,}")
        total = get_cumulative_profit()
        self.total_card.set_value(f"{total:,.0f}",
                                  COLORS["profit"] if total >= 0 else COLORS["loss"])