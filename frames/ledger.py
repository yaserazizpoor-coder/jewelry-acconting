# -*- coding: utf-8 -*-
# تعیین encoding UTF-8

import uuid
# وارد کردن uuid برای تولید شناسه گروه (در صورت نیاز)
import customtkinter as ctk
import tkinter.messagebox as msgbox
from tkinter import ttk
from datetime import datetime
from database import (get_incomplete_groups, get_transactions_by_group,
                      update_transaction_fields, update_group_status,
                      insert_transaction, delete_transaction,
                      get_last_transaction_by_type, COL)
# وارد کردن توابع دیتابیسی مورد نیاز
from date_utils import get_today_shamsi
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_SUBTITLE, FONT_BODY,
                      FONT_BODY_B, FONT_SMALL, FONT_FAMILY)

OUNCE_TO_GRAM = 4.3317
# ثابت تبدیل اونس به گرم

class LedgerFrame(ctk.CTkFrame):
    """حساب دفتری: نگه‌داری و تکمیل معاملات ناقص (مبلغ نهایی نابرابر)."""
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
        style.configure("Ledger.Treeview", background=COLORS["surface"],
                        fieldbackground=COLORS["surface"], foreground=COLORS["text"],
                        rowheight=34, borderwidth=0, font=(FONT_FAMILY, 12))
        style.configure("Ledger.Treeview.Heading", background=COLORS["surface_3"],
                        foreground=COLORS["gold"], relief="flat",
                        font=(FONT_FAMILY, 12, "bold"), padding=(6, 8))
        style.map("Ledger.Treeview", background=[("selected", COLORS["gold_dark"])],
                  foreground=[("selected", COLORS["text"])])

    def create_widgets(self):
        self._style_tree()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 12))
        ctk.CTkLabel(header, text=fa("حساب دفتری"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("معاملات ناقص — مبلغ نهایی برابر نشده؛ برای تکمیل ویرایش کنید"),
                     font=FONT_BODY, text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=4, pady=(0, 10))
        self.edit_btn = ctk.CTkButton(
            toolbar, text=fa("ویرایش / تکمیل معامله"), command=self.edit_selected,
            width=180, height=38, corner_radius=10, font=FONT_BODY_B,
            fg_color=COLORS["gold"], text_color=COLORS["bg"], hover_color=COLORS["gold_hover"])
        self.edit_btn.pack(side="right", padx=4)
        # دکمه ویرایش گروه انتخاب شده

        table_card = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=14,
                                  border_width=1, border_color=COLORS["border"])
        table_card.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        columns = ("date", "name", "types", "buy", "sell", "diff")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings",
                                 height=14, style="Ledger.Treeview")
        headings = {"date": "تاریخ", "name": "مشتری", "types": "اقلام معامله",
                    "buy": "جمع خرید", "sell": "جمع فروش", "diff": "اختلاف"}
        for col, text in headings.items():
            self.tree.heading(col, text=fa(text))
        widths = {"date": 100, "name": 130, "types": 260, "buy": 130, "sell": 130, "diff": 120}
        for col in columns:
            self.tree.column(col, width=widths[col], anchor="center")

        self.tree.tag_configure("even", background=COLORS["surface"])
        self.tree.tag_configure("odd", background=COLORS["surface_2"])

        scrollbar = ctk.CTkScrollbar(table_card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=10)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=10)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())
        # دابل کلیک نیز ویرایش را باز کند

        self._row_groups = {}  # iid -> group_id
        # دیکشنری برای نگاشت شناسه ردیف جدول به group_id

    def refresh(self):
        # به‌روزرسانی لیست گروه‌های ناقص
        for r in self.tree.get_children():
            self.tree.delete(r)
        self._row_groups = {}
        groups = get_incomplete_groups()
        # دریافت گروه‌های ناقص از دیتابیس
        for i, g in enumerate(groups):
            tag = "even" if i % 2 == 0 else "odd"
            types_text = "، ".join(fa(t) for t in g["types"])
            iid = self.tree.insert("", "end", tags=(tag,), values=(
                g["date"], fa(g["name"]), types_text,
                f"{g['buy_total']:,.0f}", f"{g['sell_total']:,.0f}",
                f"{abs(g['buy_total'] - g['sell_total']):,.0f}",
            ))
            self._row_groups[iid] = g["group_id"]

    def edit_selected(self):
        # باز کردن پنجره ویرایش برای گروه انتخاب شده
        sel = self.tree.selection()
        if not sel:
            msgbox.showinfo(fa("راهنما"), fa("یک معامله را انتخاب کنید"))
            return
        group_id = self._row_groups.get(sel[0])
        if group_id:
            LedgerEditDialog(self, group_id, self.app)
            # ایجاد دیالوگ ویرایش


class LedgerEditDialog(ctk.CTkToplevel):
    """پنجرهٔ ویرایش و تکمیل یک معاملهٔ ناقص."""
    def __init__(self, parent, group_id, app):
        super().__init__(parent)
        self.parent = parent
        self.group_id = group_id
        self.app = app
        self.title(fa("ویرایش معاملهٔ ناقص"))
        self.geometry("760x560")
        self.configure(fg_color=COLORS["bg"])
        self.transient(parent)
        self.after(100, self.lift)
        # تنظیمات اولیه پنجره

        self.row_widgets = []   # list of dicts {trans_id, type, side, name, desc, final_var, ...}
        self.create_widgets()
        self.load_rows()

    def create_widgets(self):
        # ساخت ویجت‌های پنجره ویرایش
        ctk.CTkLabel(self, text=fa("ویرایش و تکمیل معامله"), font=FONT_SUBTITLE,
                     text_color=COLORS["text"]).pack(anchor="e", padx=16, pady=(14, 6))

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg"],
                                             label_text=fa("ردیف‌های این معامله"),
                                             label_fg_color=COLORS["surface"],
                                             label_text_color=COLORS["text_muted"])
        self.scroll.pack(fill="both", expand=True, padx=12, pady=6)

        # افزودن ردیف آبشده برای برابرسازی
        add_bar = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=12,
                               border_width=1, border_color=COLORS["border"])
        add_bar.pack(fill="x", padx=12, pady=(4, 6))
        ctk.CTkLabel(add_bar, text=fa("افزودن ردیف برابرساز:"), font=FONT_SMALL,
                     text_color=COLORS["text_muted"]).pack(side="right", padx=(12, 6), pady=10)
        ctk.CTkButton(add_bar, text=fa("+ فروش آبشده"), width=120, height=32, corner_radius=8,
                      font=FONT_SMALL, fg_color="#ec4899", hover_color="#f472b6",
                      text_color="white",
                      command=lambda: self.add_abshodeh_row("فروش آبشده")).pack(side="right", padx=4, pady=8)
        ctk.CTkButton(add_bar, text=fa("+ خرید آبشده"), width=120, height=32, corner_radius=8,
                      font=FONT_SMALL, fg_color="#6366f1", hover_color="#818cf8",
                      text_color="white",
                      command=lambda: self.add_abshodeh_row("خرید آبشده")).pack(side="right", padx=4, pady=8)
        # دکمه‌های افزودن ردیف آبشده جدید

        # خلاصهٔ موازنه
        self.balance_label = ctk.CTkLabel(self, text="", font=FONT_BODY_B,
                                          text_color=COLORS["text"])
        self.balance_label.pack(anchor="e", padx=16, pady=(2, 6))

        # دکمه‌ها
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(btns, text=fa("ذخیرهٔ تغییرات"), command=self.save_changes,
                      width=140, height=40, corner_radius=10, font=FONT_BODY_B,
                      fg_color=COLORS["blue"], hover_color=COLORS["blue_hover"],
                      text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("تکمیل و خروج از حساب دفتری"), command=self.complete,
                      width=210, height=40, corner_radius=10, font=FONT_BODY_B,
                      fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                      text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("بستن"), command=self.destroy,
                      width=90, height=40, corner_radius=10, font=FONT_BODY_B,
                      fg_color="transparent", border_width=1, border_color=COLORS["border"],
                      text_color=COLORS["text_muted"], hover_color=COLORS["surface_2"]).pack(side="left", padx=4)

    def _parse(self, s):
        # تبدیل رشته به عدد
        try:
            return float(str(s).replace(',', ''))
        except Exception:
            return 0.0

    def _side(self, ttype):
        # تشخیص سمت معامله (buy/sell)
        if ttype in ("خرید ویترین", "خرید آبشده"):
            return "buy"
        if ttype in ("فروش ویترین", "فروش آبشده"):
            return "sell"
        return None

    def load_rows(self):
        # بارگذاری ردیف‌های موجود گروه
        for w in self.scroll.winfo_children():
            w.destroy()
        self.row_widgets = []
        rows = get_transactions_by_group(self.group_id)
        for r in rows:
            self._build_row_widget(
                trans_id=r[COL["id"]], ttype=r[COL["transaction_type"]],
                name=r[COL["customer_name"]] or "", desc=r[COL["gold_description"]] or "",
                spot=r[COL["spot_price"]] or 0, final=r[COL["final_price"]] or 0,
                is_new=False)
        self.update_balance()

    def add_abshodeh_row(self, ttype):
        # افزودن ردیف آبشده جدید (برای برابرسازی)
        self._build_row_widget(trans_id=None, ttype=ttype, name="", desc="",
                               spot=0, final=0, is_new=True)
        self.update_balance()

    def _build_row_widget(self, trans_id, ttype, name, desc, spot, final, is_new):
        # ساخت یک کارت (فریم) برای هر ردیف
        card = ctk.CTkFrame(self.scroll, fg_color=COLORS["surface"], corner_radius=10,
                            border_width=1, border_color=COLORS["border"])
        card.pack(fill="x", padx=4, pady=5)

        type_colors = {"فروش ویترین": COLORS["green"], "خرید ویترین": COLORS["blue"],
                       "تبدیل": COLORS["gold"], "خرید آبشده": "#6366f1", "فروش آبشده": "#ec4899"}
        ctk.CTkLabel(card, text=fa(ttype), width=92, height=30, anchor="center",
                     fg_color=type_colors.get(ttype, COLORS["gold"]), text_color="white",
                     corner_radius=8, font=(FONT_FAMILY, 11, "bold")).pack(side="right", padx=6, pady=8)
        # برچسب نوع معامله

        name_var = ctk.StringVar(value=name)
        desc_var = ctk.StringVar(value=desc)
        spot_var = ctk.StringVar(value=f"{spot:,.0f}" if spot else "0")
        final_var = ctk.StringVar(value=f"{final:,.0f}" if final else "0")

        def mk_entry(var, ph, width):
            e = ctk.CTkEntry(card, textvariable=var, width=width, height=30, justify="right",
                             placeholder_text=fa(ph), fg_color=COLORS["input_bg"],
                             border_color=COLORS["border"], font=(FONT_FAMILY, 11))
            e.pack(side="right", padx=4, pady=8)
            e.bind("<FocusIn>", lambda ev, w=e: (w.select_range(0, 'end'), w.icursor('end')))
            return e

        mk_entry(name_var, "نام", 90)
        mk_entry(desc_var, "شرح", 100)
        mk_entry(spot_var, "مظنه", 90)
        fe = mk_entry(final_var, "قیمت نهایی", 100)
        final_var.trace_add('write', lambda *a: self.update_balance())
        # با تغییر قیمت نهایی، موازنه به‌روز شود

        if is_new:
            ctk.CTkButton(card, text="✖", width=30, height=30, corner_radius=8,
                          fg_color=COLORS["red"], hover_color=COLORS["red_hover"],
                          font=(FONT_FAMILY, 12, "bold"),
                          command=lambda c=card: self._remove_new(c)).pack(side="left", padx=6, pady=8)
            # دکمه حذف برای ردیف‌های جدید

        self.row_widgets.append({
            "card": card, "trans_id": trans_id, "type": ttype, "side": self._side(ttype),
            "name_var": name_var, "desc_var": desc_var, "spot_var": spot_var,
            "final_var": final_var, "is_new": is_new,
        })

    def _remove_new(self, card):
        # حذف ردیف جدید اضافه شده
        self.row_widgets = [w for w in self.row_widgets if w["card"] is not card]
        card.destroy()
        self.update_balance()

    def update_balance(self):
        # محاسبه و نمایش تراز خرید و فروش
        buy = sum(self._parse(w["final_var"].get()) for w in self.row_widgets if w["side"] == "buy")
        sell = sum(self._parse(w["final_var"].get()) for w in self.row_widgets if w["side"] == "sell")
        diff = abs(buy - sell)
        balanced = diff < 1
        color = COLORS["profit"] if balanced else COLORS["loss"]
        state = "برابر است ✓" if balanced else f"اختلاف: {diff:,.0f}"
        self.balance_label.configure(
            text=fa(f"جمع خرید: {buy:,.0f}    جمع فروش: {sell:,.0f}    {state}"),
            text_color=color)
        return balanced

    def _compute_abshodeh(self, ttype, spot, final):
        """محاسبهٔ وزن و سود ردیف آبشدهٔ جدید مطابق منطق ثبت معامله."""
        if spot <= 0 or final <= 0:
            return 0.0, 0.0, 0.0
        price_per_gram = spot / OUNCE_TO_GRAM
        weight_calc = final / price_per_gram
        profit = 0.0
        if ttype == "خرید آبشده":
            last_sell = get_last_transaction_by_type("فروش ویترین")
            if last_sell and last_sell[0]:
                prev_spot = last_sell[0]
                profit = ((prev_spot - spot) / prev_spot) * weight_calc
        else:  # فروش آبشده
            last_buy = get_last_transaction_by_type("خرید ویترین")
            if last_buy and last_buy[0]:
                prev_spot_buy = last_buy[0]
                profit = ((spot - prev_spot_buy) / prev_spot_buy) * weight_calc
        return price_per_gram, weight_calc, profit

    def save_changes(self, silent=False):
        # ذخیره تغییرات اعمال شده در ردیف‌ها
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        date_str = get_today_shamsi()
        for w in self.row_widgets:
            name = w["name_var"].get().strip()
            desc = w["desc_var"].get().strip()
            spot = self._parse(w["spot_var"].get())
            final = self._parse(w["final_var"].get())
            if w["is_new"]:
                if not name:
                    name = self._first_existing_name()
                ppg, weight_calc, profit = self._compute_abshodeh(w["type"], spot, final)
                record = (
                    date_str, w["type"], name, desc, weight_calc, None, None,
                    spot, final, 0.0, 0.0, ppg, profit, profit, timestamp,
                    self.group_id, "incomplete",
                )
                insert_transaction(record)
            else:
                fields = {"customer_name": name, "gold_description": desc}
                if w["type"] in ("خرید آبشده", "فروش آبشده"):
                    ppg, weight_calc, profit = self._compute_abshodeh(w["type"], spot, final)
                    fields.update({"spot_price": spot, "final_price": final,
                                   "price_per_gram": ppg, "weight": weight_calc,
                                   "item_profit": profit, "transaction_profit": profit})
                else:
                    fields.update({"spot_price": spot, "final_price": final})
                update_transaction_fields(w["trans_id"], fields)
        self.app.refresh_all()
        if not silent:
            msgbox.showinfo(fa("ذخیره شد"), fa("تغییرات ذخیره شد"))
        self.load_rows()
        # بارگذاری مجدد ردیف‌ها

    def _first_existing_name(self):
        # پیدا کردن اولین نام غیر خالی در بین ردیف‌ها
        for w in self.row_widgets:
            if w["name_var"].get().strip():
                return w["name_var"].get().strip()
        return ""

    def complete(self):
        # تکمیل گروه و خروج از حساب دفتری
        if not self.update_balance():
            msgbox.showerror(fa("خطا"),
                             fa("مبلغ نهایی هنوز برابر نیست. ابتدا معامله را برابر کنید."))
            return
        self.save_changes(silent=True)
        update_group_status(self.group_id, "complete")
        self.app.refresh_all()
        msgbox.showinfo(fa("تکمیل شد"), fa("معامله تکمیل و از حساب دفتری خارج شد"))
        self.destroy()