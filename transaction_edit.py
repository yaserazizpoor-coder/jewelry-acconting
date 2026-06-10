# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter.messagebox as msgbox
from database import (COL, get_transaction_by_id, update_transaction_fields,
                      delete_transaction, get_last_transaction_by_type)
from models import calculate_conversion
from ui_theme import fa, COLORS, FONT_SUBTITLE, FONT_BODY, FONT_BODY_B, FONT_SMALL, FONT_FAMILY

OUNCE_TO_GRAM = 4.3317
JEWELRY_DESCRIPTIONS = ["?????", "??????", "??????", "?????", "?????", "???????", "???????", "?????", "????", "??????"]
ABSHODEH_DESCRIPTIONS = ["?????", "????? ?????"]
ABSHODEH_TYPES = ("???? ?????", "???? ?????")


def description_options(transaction_type):
    return ABSHODEH_DESCRIPTIONS if transaction_type in ABSHODEH_TYPES else JEWELRY_DESCRIPTIONS


def bind_description_autocomplete(entry, var, transaction_type):
    options = description_options(transaction_type)

    def complete(_event=None):
        text = var.get().strip()
        if not text:
            return
        for option in options:
            if option.startswith(text) and option != text:
                var.set(option)
                entry.icursor('end')
                entry.select_range(len(text), 'end')
                break

    entry.bind('<KeyRelease>', complete)


class TransactionEditDialog(ctk.CTkToplevel):
    def __init__(self, parent, trans_id, app, on_change=None):
        super().__init__(parent)
        self.parent = parent
        self.trans_id = trans_id
        self.app = app
        self.on_change = on_change
        self.row = get_transaction_by_id(trans_id)
        if not self.row:
            msgbox.showerror(fa("???"), fa("?????? ???? ???"))
            self.destroy()
            return
        self.transaction_type = self.row[COL["transaction_type"]]
        self.title(fa("?????? ???? ??????"))
        self.geometry("560x560")
        self.configure(fg_color=COLORS["bg"])
        self.transient(parent)
        self.after(100, self.lift)
        self.create_vars()
        self.create_widgets()
        self.recalculate()

    def create_vars(self):
        r = self.row
        self.date_var = ctk.StringVar(value=r[COL["date"]] or "")
        self.name_var = ctk.StringVar(value=r[COL["customer_name"]] or "")
        self.desc_var = ctk.StringVar(value=r[COL["gold_description"]] or "")
        self.weight_var = ctk.StringVar(value=self._fmt(r[COL["weight"]]))
        self.weight_paid_var = ctk.StringVar(value=self._fmt(r[COL["weight_paid"]]))
        self.weight_received_var = ctk.StringVar(value=self._fmt(r[COL["weight_received"]]))
        self.spot_var = ctk.StringVar(value=self._fmt(r[COL["spot_price"]], 0))
        self.final_var = ctk.StringVar(value=self._fmt(r[COL["final_price"]], 0))
        self.fee_var = ctk.StringVar(value="0.00")
        self.ppg_var = ctk.StringVar(value="0.00")
        self.profit_var = ctk.StringVar(value="0.00")

    def create_widgets(self):
        ctk.CTkLabel(self, text=fa("?????? ???? ??????"), font=FONT_SUBTITLE,
                     text_color=COLORS["text"]).pack(anchor="e", padx=18, pady=(16, 4))
        ctk.CTkLabel(self, text=fa(self.transaction_type), font=FONT_BODY_B,
                     text_color=COLORS["gold"]).pack(anchor="e", padx=18, pady=(0, 10))

        form = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                            border_width=1, border_color=COLORS["border"])
        form.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self._field(form, "?????", self.date_var, 0)
        self._field(form, "???", self.name_var, 1)
        desc_entry = self._field(form, "??? ???", self.desc_var, 2)
        bind_description_autocomplete(desc_entry, self.desc_var, self.transaction_type)

        row = 3
        if self.transaction_type == "?????":
            self._field(form, "??? ???????", self.weight_paid_var, row); row += 1
            self._field(form, "??? ???????", self.weight_received_var, row); row += 1
        elif self.transaction_type in ABSHODEH_TYPES:
            self._field(form, "????", self.spot_var, row); row += 1
            self._field(form, "???? ?????", self.final_var, row); row += 1
            self._readonly(form, "??? ??????????", self.weight_var, row); row += 1
        else:
            self._field(form, "???", self.weight_var, row); row += 1
            self._field(form, "????", self.spot_var, row); row += 1
            self._field(form, "???? ?????", self.final_var, row); row += 1

        self._readonly(form, "????", self.fee_var, row); row += 1
        self._readonly(form, "???? ?? ???", self.ppg_var, row); row += 1
        self._readonly(form, "???/????", self.profit_var, row)
        form.columnconfigure(1, weight=1)

        for var in (self.weight_var, self.weight_paid_var, self.weight_received_var, self.spot_var, self.final_var):
            var.trace_add('write', lambda *a: self.recalculate())

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(btns, text=fa("?????"), command=self.save, width=105, height=38,
                      corner_radius=10, font=FONT_BODY_B, fg_color=COLORS["green"],
                      hover_color=COLORS["green_hover"], text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("??? ??? ????"), command=self.delete, width=120, height=38,
                      corner_radius=10, font=FONT_BODY_B, fg_color=COLORS["red"],
                      hover_color=COLORS["red_hover"], text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("????"), command=self.destroy, width=90, height=38,
                      corner_radius=10, font=FONT_BODY_B, fg_color="transparent",
                      border_width=1, border_color=COLORS["border"],
                      text_color=COLORS["text_muted"], hover_color=COLORS["surface_2"]).pack(side="left", padx=4)

    def _field(self, parent, label, var, row):
        ctk.CTkLabel(parent, text=fa(label), font=FONT_SMALL, text_color=COLORS["text_muted"]).grid(row=row, column=2, sticky="e", padx=(8, 14), pady=7)
        entry = ctk.CTkEntry(parent, textvariable=var, height=34, justify="right",
                             fg_color=COLORS["input_bg"], border_color=COLORS["border"],
                             font=(FONT_FAMILY, 12))
        entry.grid(row=row, column=1, sticky="ew", padx=8, pady=7)
        entry.bind('<FocusIn>', lambda e, w=entry: (w.select_range(0, 'end'), w.icursor('end')))
        return entry

    def _readonly(self, parent, label, var, row):
        ctk.CTkLabel(parent, text=fa(label), font=FONT_SMALL, text_color=COLORS["text_muted"]).grid(row=row, column=2, sticky="e", padx=(8, 14), pady=7)
        ctk.CTkLabel(parent, textvariable=var, height=34, anchor="center",
                     fg_color=COLORS["surface_2"], corner_radius=8,
                     text_color=COLORS["text"], font=(FONT_FAMILY, 12, "bold")).grid(row=row, column=1, sticky="ew", padx=8, pady=7)

    def _parse(self, value):
        try:
            return float(str(value).replace(',', ''))
        except Exception:
            return 0.0

    def _fmt(self, value, digits=2):
        if value is None:
            return "0"
        try:
            value = float(value)
            return f"{value:,.{digits}f}" if digits else f"{value:,.0f}"
        except Exception:
            return "0"

    def recalculate(self):
        try:
            t = self.transaction_type
            fee = ppg = profit = item_profit = 0.0
            weight = self._parse(self.weight_var.get())
            paid = self._parse(self.weight_paid_var.get())
            received = self._parse(self.weight_received_var.get())
            spot = self._parse(self.spot_var.get())
            final = self._parse(self.final_var.get())

            if t == "?????":
                calc = calculate_conversion(paid, received)
                fee = calc['fee']
                profit = item_profit = calc['profit']
            elif t in ABSHODEH_TYPES:
                if spot > 0 and final > 0:
                    ppg = spot / OUNCE_TO_GRAM
                    weight = final / ppg
                    self.weight_var.set(f"{weight:,.3f}")
                    if t == "???? ?????":
                        ref = get_last_transaction_by_type("???? ??????")
                        profit = (((ref[0] - spot) / ref[0]) * weight) if ref and ref[0] else 0.0
                    else:
                        ref = get_last_transaction_by_type("???? ??????")
                        profit = (((spot - ref[0]) / ref[0]) * weight) if ref and ref[0] else 0.0
                    item_profit = profit
            else:
                if weight > 0 and spot > 0 and final > 0:
                    ppg = final / weight
                    base = spot / OUNCE_TO_GRAM
                    fee = ((ppg / base) - 1) * 100 if base else 0.0
                    profit = (fee / 100) * weight
                    if t == "???? ??????":
                        ref = get_last_transaction_by_type("???? ??????")
                        if ref and ref[0]:
                            profit += ((ref[0] - spot) / ref[0]) * weight
                    item_profit = profit

            self.fee_var.set(f"{fee:,.2f}")
            self.ppg_var.set(f"{ppg:,.2f}")
            self.profit_var.set(f"{profit:,.2f}")
            self._calculated = {"fee": fee, "profit_fee": fee if t != "?????" else 0.0,
                                "price_per_gram": ppg, "item_profit": item_profit,
                                "transaction_profit": profit, "weight": weight}
        except Exception:
            pass

    def save(self):
        self.recalculate()
        calc = getattr(self, '_calculated', {})
        fields = {
            "date": self.date_var.get().strip(),
            "customer_name": self.name_var.get().strip(),
            "gold_description": self.desc_var.get().strip(),
            "weight": calc.get("weight", self._parse(self.weight_var.get())),
            "weight_paid": self._parse(self.weight_paid_var.get()) if self.transaction_type == "?????" else None,
            "weight_received": self._parse(self.weight_received_var.get()) if self.transaction_type == "?????" else None,
            "spot_price": self._parse(self.spot_var.get()) if self.transaction_type != "?????" else None,
            "final_price": self._parse(self.final_var.get()) if self.transaction_type != "?????" else None,
            "fee": calc.get("fee", 0.0),
            "profit_fee": calc.get("profit_fee", 0.0),
            "price_per_gram": calc.get("price_per_gram", 0.0),
            "item_profit": calc.get("item_profit", 0.0),
            "transaction_profit": calc.get("transaction_profit", 0.0),
        }
        update_transaction_fields(self.trans_id, fields)
        self._notify_change()
        msgbox.showinfo(fa("????? ??"), fa("???? ?????? ????? ??"))
        self.destroy()

    def delete(self):
        if not msgbox.askyesno(fa("???"), fa("??? ???? ?????? ??? ????")):
            return
        delete_transaction(self.trans_id)
        self._notify_change()
        self.destroy()

    def _notify_change(self):
        if self.on_change:
            self.on_change()
        if hasattr(self.parent, 'refresh'):
            self.parent.refresh()
        if hasattr(self.app, 'refresh_all'):
            self.app.refresh_all()
