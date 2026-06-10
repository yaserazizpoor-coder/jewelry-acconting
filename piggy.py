# -*- coding: utf-8 -*-
import customtkinter as ctk
import tkinter.messagebox as msgbox
from tkinter import ttk
from datetime import datetime
from database import (create_piggy_account, get_all_piggy_accounts,
                      search_piggy_accounts, get_piggy_account, update_piggy_account,
                      delete_piggy_account, add_piggy_transaction,
                      get_piggy_transactions, update_piggy_transaction,
                      delete_piggy_transaction, get_piggy_balance)
from date_utils import get_today_shamsi, is_valid_shamsi_date
from ui_theme import (fa, COLORS, FONT_TITLE, FONT_SUBTITLE, FONT_BODY,
                      FONT_BODY_B, FONT_SMALL, FONT_FAMILY)


class PiggyFrame(ctk.CTkFrame):
    """قلک طلا: حساب اشخاص برای طلای نگه‌داری‌شده نزد ما."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.app = app
        self.selected_account_id = None
        self.create_widgets()
        self.refresh()

    def _style_tree(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        for name in ("Piggy.Treeview", "PiggyTx.Treeview"):
            style.configure(name, background=COLORS["surface"],
                            fieldbackground=COLORS["surface"], foreground=COLORS["text"],
                            rowheight=32, borderwidth=0, font=(FONT_FAMILY, 12))
            style.configure(name + ".Heading", background=COLORS["surface_3"],
                            foreground=COLORS["gold"], relief="flat",
                            font=(FONT_FAMILY, 12, "bold"), padding=(6, 8))
            style.map(name, background=[("selected", COLORS["gold_dark"])],
                      foreground=[("selected", COLORS["text"])])

    def create_widgets(self):
        self._style_tree()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(0, 10))
        ctk.CTkLabel(header, text=fa("قلک طلا"), font=FONT_TITLE,
                     text_color=COLORS["text"], anchor="e").pack(anchor="e")
        ctk.CTkLabel(header, text=fa("حساب اشخاص برای طلای نگه‌داری‌شده نزد ما"),
                     font=FONT_BODY, text_color=COLORS["text_muted"], anchor="e").pack(anchor="e")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=4)

        # ---------- ستون راست: لیست حساب‌ها ----------
        right = ctk.CTkFrame(body, fg_color=COLORS["surface"], corner_radius=14,
                             border_width=1, border_color=COLORS["border"], width=380)
        right.pack(side="right", fill="y", padx=(8, 0))
        right.pack_propagate(False)

        topbar = ctk.CTkFrame(right, fg_color="transparent")
        topbar.pack(fill="x", padx=10, pady=10)
        self.search_entry = ctk.CTkEntry(topbar, width=170, height=36, justify="right",
                                         placeholder_text=fa("جست‌وجوی حساب…"),
                                         fg_color=COLORS["input_bg"], border_color=COLORS["border"],
                                         font=(FONT_FAMILY, 12))
        self.search_entry.pack(side="right", padx=(0, 6))
        self.search_entry.bind("<Return>", lambda e: self.search_accounts())
        ctk.CTkButton(topbar, text=fa("جست‌وجو"), width=80, height=36, corner_radius=10,
                      font=FONT_SMALL, fg_color=COLORS["gold"], text_color=COLORS["bg"],
                      hover_color=COLORS["gold_hover"], command=self.search_accounts).pack(side="right", padx=4)

        ctk.CTkButton(right, text=fa("+ ساخت حساب جدید"), height=38, corner_radius=10,
                      font=FONT_BODY_B, fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                      text_color="white", command=self.new_account).pack(fill="x", padx=10, pady=(0, 8))

        acc_card = ctk.CTkFrame(right, fg_color="transparent")
        acc_card.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.acc_tree = ttk.Treeview(acc_card, columns=("id", "name", "balance"),
                                     show="headings", style="Piggy.Treeview", height=16)
        for col, text in {"id": "شناسه", "name": "نام", "balance": "موجودی (گرم)"}.items():
            self.acc_tree.heading(col, text=fa(text))
        self.acc_tree.column("id", width=50, anchor="center")
        self.acc_tree.column("name", width=180, anchor="center")
        self.acc_tree.column("balance", width=110, anchor="center")
        self.acc_tree.tag_configure("even", background=COLORS["surface"])
        self.acc_tree.tag_configure("odd", background=COLORS["surface_2"])
        self.acc_tree.pack(fill="both", expand=True)
        self.acc_tree.bind("<<TreeviewSelect>>", lambda e: self.on_select_account())

        # ---------- ستون چپ: جزئیات حساب ----------
        self.detail = ctk.CTkFrame(body, fg_color=COLORS["surface"], corner_radius=14,
                                   border_width=1, border_color=COLORS["border"])
        self.detail.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self._build_detail_placeholder()

    def _build_detail_placeholder(self):
        for w in self.detail.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.detail, text=fa("یک حساب را انتخاب کنید یا حساب جدید بسازید"),
                     font=FONT_BODY, text_color=COLORS["text_muted"]).pack(expand=True)

    # ---------------------------------------------------------------- list
    def refresh(self):
        self._load_accounts(get_all_piggy_accounts())

    def search_accounts(self):
        term = self.search_entry.get().strip()
        if not term:
            self.refresh()
            return
        self._load_accounts(search_piggy_accounts(term))

    def _load_accounts(self, accounts):
        for r in self.acc_tree.get_children():
            self.acc_tree.delete(r)
        for i, a in enumerate(accounts):
            tag = "even" if i % 2 == 0 else "odd"
            bal = get_piggy_balance(a[0])
            self.acc_tree.insert("", "end", iid=str(a[0]), tags=(tag,),
                                 values=(a[0], fa(a[1] or ""), f"{bal:,.3f}"))

    def on_select_account(self):
        sel = self.acc_tree.selection()
        if not sel:
            return
        self.selected_account_id = int(sel[0])
        self._build_detail()

    # ---------------------------------------------------------------- detail
    def _build_detail(self):
        for w in self.detail.winfo_children():
            w.destroy()
        acc = get_piggy_account(self.selected_account_id)
        if not acc:
            self._build_detail_placeholder()
            return

        head = ctk.CTkFrame(self.detail, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(head, text=fa(acc[1] or ""), font=FONT_SUBTITLE,
                     text_color=COLORS["text"], anchor="e").pack(side="right")
        ctk.CTkButton(head, text=fa("ویرایش حساب"), width=110, height=32, corner_radius=8,
                      font=FONT_SMALL, fg_color=COLORS["blue"], hover_color=COLORS["blue_hover"],
                      text_color="white", command=self.edit_account).pack(side="left", padx=4)
        ctk.CTkButton(head, text=fa("حذف حساب"), width=90, height=32, corner_radius=8,
                      font=FONT_SMALL, fg_color=COLORS["red"], hover_color=COLORS["red_hover"],
                      text_color="white", command=self.delete_account).pack(side="left", padx=4)

        info = ctk.CTkFrame(self.detail, fg_color=COLORS["surface_2"], corner_radius=10)
        info.pack(fill="x", padx=16, pady=(0, 8))
        bal = get_piggy_balance(self.selected_account_id)
        ctk.CTkLabel(info, text=fa(f"موجودی قلک: {bal:,.3f} گرم"), font=FONT_BODY_B,
                     text_color=COLORS["gold"], anchor="e").pack(anchor="e", padx=14, pady=(8, 2))
        meta = []
        if acc[2]:
            meta.append(f"تلفن: {acc[2]}")
        if acc[3]:
            meta.append(f"توضیح: {acc[3]}")
        if meta:
            ctk.CTkLabel(info, text=fa("   |   ".join(meta)), font=FONT_SMALL,
                         text_color=COLORS["text_muted"], anchor="e").pack(anchor="e", padx=14, pady=(0, 8))

        ctk.CTkButton(self.detail, text=fa("+ افزودن معامله جدید"), height=36, corner_radius=10,
                      font=FONT_BODY_B, fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                      text_color="white", command=self.add_transaction).pack(fill="x", padx=16, pady=(0, 8))

        tx_card = ctk.CTkFrame(self.detail, fg_color="transparent")
        tx_card.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        self.tx_tree = ttk.Treeview(tx_card,
                                    columns=("id", "date", "desc", "dir", "weight", "note"),
                                    show="headings", style="PiggyTx.Treeview", height=10)
        heads = {"id": "شناسه", "date": "تاریخ", "desc": "شرح", "dir": "نوع",
                 "weight": "وزن (گرم)", "note": "یادداشت"}
        for col, text in heads.items():
            self.tx_tree.heading(col, text=fa(text))
        widths = {"id": 50, "date": 95, "desc": 150, "dir": 80, "weight": 100, "note": 140}
        for col in widths:
            self.tx_tree.column(col, width=widths[col], anchor="center")
        self.tx_tree.tag_configure("even", background=COLORS["surface"])
        self.tx_tree.tag_configure("odd", background=COLORS["surface_2"])
        self.tx_tree.pack(fill="both", expand=True)
        self.tx_tree.bind("<Double-1>", lambda e: self.edit_transaction())

        self._load_transactions()

    def _load_transactions(self):
        for r in self.tx_tree.get_children():
            self.tx_tree.delete(r)
        rows = get_piggy_transactions(self.selected_account_id)
        for i, t in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            direction = "افزودن" if t[5] == "in" else "برداشت"
            self.tx_tree.insert("", "end", iid=str(t[0]), tags=(tag,), values=(
                t[0], t[2] or "", fa(t[3] or ""), fa(direction),
                f"{(t[4] or 0):,.3f}", fa(t[7] or ""),
            ))

    # ---------------------------------------------------------------- actions
    def new_account(self):
        PiggyAccountDialog(self, None)

    def edit_account(self):
        if self.selected_account_id:
            PiggyAccountDialog(self, self.selected_account_id)

    def delete_account(self):
        if not self.selected_account_id:
            return
        if msgbox.askyesno(fa("حذف حساب"),
                           fa("این حساب و همهٔ معاملات آن حذف شود؟")):
            delete_piggy_account(self.selected_account_id)
            self.selected_account_id = None
            self.refresh()
            self._build_detail_placeholder()

    def add_transaction(self):
        if self.selected_account_id:
            PiggyTransactionDialog(self, self.selected_account_id, None)

    def edit_transaction(self):
        sel = self.tx_tree.selection()
        if sel and self.selected_account_id:
            PiggyTransactionDialog(self, self.selected_account_id, int(sel[0]))


class PiggyAccountDialog(ctk.CTkToplevel):
    def __init__(self, parent, account_id):
        super().__init__(parent)
        self.parent = parent
        self.account_id = account_id
        self.title(fa("حساب قلک طلا"))
        self.geometry("420x340")
        self.configure(fg_color=COLORS["bg"])
        self.transient(parent)
        self.after(100, self.lift)

        ctk.CTkLabel(self, text=fa("ویرایش حساب" if account_id else "ساخت حساب جدید"),
                     font=FONT_SUBTITLE, text_color=COLORS["text"]).pack(anchor="e", padx=18, pady=(16, 10))

        self.name_var = ctk.StringVar()
        self.phone_var = ctk.StringVar()
        self.note_var = ctk.StringVar()

        self._field("نام شخص", self.name_var)
        self._field("شماره تلفن", self.phone_var)
        self._field("توضیحات", self.note_var)

        if account_id:
            acc = get_piggy_account(account_id)
            if acc:
                self.name_var.set(acc[1] or "")
                self.phone_var.set(acc[2] or "")
                self.note_var.set(acc[3] or "")

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=18)
        ctk.CTkButton(btns, text=fa("ذخیره"), command=self.save, height=40, corner_radius=10,
                      font=FONT_BODY_B, fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                      text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("انصراف"), command=self.destroy, height=40, corner_radius=10,
                      font=FONT_BODY_B, fg_color="transparent", border_width=1,
                      border_color=COLORS["border"], text_color=COLORS["text_muted"],
                      hover_color=COLORS["surface_2"]).pack(side="left", padx=4)

    def _field(self, label, var):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=6)
        ctk.CTkLabel(row, text=fa(label + ":"), font=FONT_BODY_B, width=100,
                     text_color=COLORS["text"], anchor="e").pack(side="right", padx=(8, 6))
        e = ctk.CTkEntry(row, textvariable=var, height=34, justify="right",
                         fg_color=COLORS["input_bg"], border_color=COLORS["border"],
                         font=(FONT_FAMILY, 12))
        e.pack(side="right", fill="x", expand=True)
        e.bind("<FocusIn>", lambda ev, w=e: (w.select_range(0, 'end'), w.icursor('end')))

    def save(self):
        name = self.name_var.get().strip()
        if not name:
            msgbox.showerror(fa("خطا"), fa("نام شخص الزامی است"))
            return
        if self.account_id:
            update_piggy_account(self.account_id, name, self.phone_var.get().strip(),
                                 self.note_var.get().strip())
        else:
            create_piggy_account(name, self.phone_var.get().strip(),
                                 self.note_var.get().strip(),
                                 datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.parent.refresh()
        if self.parent.selected_account_id:
            self.parent._build_detail()
        self.destroy()


class PiggyTransactionDialog(ctk.CTkToplevel):
    def __init__(self, parent, account_id, trans_id):
        super().__init__(parent)
        self.parent = parent
        self.account_id = account_id
        self.trans_id = trans_id
        self.title(fa("معاملهٔ قلک طلا"))
        self.geometry("440x420")
        self.configure(fg_color=COLORS["bg"])
        self.transient(parent)
        self.after(100, self.lift)

        ctk.CTkLabel(self, text=fa("ویرایش معامله" if trans_id else "افزودن معامله"),
                     font=FONT_SUBTITLE, text_color=COLORS["text"]).pack(anchor="e", padx=18, pady=(16, 10))

        self.date_var = ctk.StringVar(value=get_today_shamsi())
        self.desc_var = ctk.StringVar()
        self.weight_var = ctk.StringVar(value="0")
        self.spot_var = ctk.StringVar(value="0")
        self.note_var = ctk.StringVar()
        self.dir_var = ctk.StringVar(value="in")

        self._field("تاریخ (شمسی)", self.date_var)
        self._field("شرح طلا", self.desc_var)
        self._field("وزن (گرم)", self.weight_var)
        self._field("مظنه (اختیاری)", self.spot_var)
        self._field("یادداشت", self.note_var)

        # جهت: افزودن یا برداشت
        dir_row = ctk.CTkFrame(self, fg_color="transparent")
        dir_row.pack(fill="x", padx=18, pady=6)
        ctk.CTkLabel(dir_row, text=fa("نوع:"), font=FONT_BODY_B, width=100,
                     text_color=COLORS["text"], anchor="e").pack(side="right", padx=(8, 6))
        ctk.CTkSegmentedButton(dir_row, values=[fa("افزودن به قلک"), fa("برداشت از قلک")],
                               command=self._on_dir,
                               font=(FONT_FAMILY, 12)).pack(side="right", fill="x", expand=True)
        self._dir_map = {fa("افزودن به قلک"): "in", fa("برداشت از قلک"): "out"}

        if trans_id:
            self._load_existing()

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=18, pady=16)
        ctk.CTkButton(btns, text=fa("ذخیره"), command=self.save, height=40, corner_radius=10,
                      font=FONT_BODY_B, fg_color=COLORS["green"], hover_color=COLORS["green_hover"],
                      text_color="white").pack(side="right", padx=4)
        if trans_id:
            ctk.CTkButton(btns, text=fa("حذف"), command=self.delete, height=40, corner_radius=10,
                          font=FONT_BODY_B, fg_color=COLORS["red"], hover_color=COLORS["red_hover"],
                          text_color="white").pack(side="right", padx=4)
        ctk.CTkButton(btns, text=fa("انصراف"), command=self.destroy, height=40, corner_radius=10,
                      font=FONT_BODY_B, fg_color="transparent", border_width=1,
                      border_color=COLORS["border"], text_color=COLORS["text_muted"],
                      hover_color=COLORS["surface_2"]).pack(side="left", padx=4)

    def _field(self, label, var):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=5)
        ctk.CTkLabel(row, text=fa(label + ":"), font=FONT_BODY_B, width=110,
                     text_color=COLORS["text"], anchor="e").pack(side="right", padx=(8, 6))
        e = ctk.CTkEntry(row, textvariable=var, height=34, justify="right",
                         fg_color=COLORS["input_bg"], border_color=COLORS["border"],
                         font=(FONT_FAMILY, 12))
        e.pack(side="right", fill="x", expand=True)
        e.bind("<FocusIn>", lambda ev, w=e: (w.select_range(0, 'end'), w.icursor('end')))

    def _on_dir(self, value):
        self.dir_var.set(self._dir_map.get(value, "in"))

    def _parse(self, s):
        try:
            return float(str(s).replace(',', ''))
        except Exception:
            return 0.0

    def _load_existing(self):
        for t in get_piggy_transactions(self.account_id):
            if t[0] == self.trans_id:
                self.date_var.set(t[2] or get_today_shamsi())
                self.desc_var.set(t[3] or "")
                self.weight_var.set(str(t[4] or 0))
                self.spot_var.set(str(t[6] or 0))
                self.note_var.set(t[7] or "")
                self.dir_var.set(t[5] or "in")
                break

    def save(self):
        date_str = self.date_var.get().strip()
        if not is_valid_shamsi_date(date_str):
            msgbox.showerror(fa("خطا"), fa("تاریخ نامعتبر"))
            return
        weight = self._parse(self.weight_var.get())
        if weight <= 0:
            msgbox.showerror(fa("خطا"), fa("وزن باید مثبت باشد"))
            return
        spot = self._parse(self.spot_var.get())
        if self.trans_id:
            update_piggy_transaction(self.trans_id, date_str, self.desc_var.get().strip(),
                                     weight, self.dir_var.get(), spot, self.note_var.get().strip())
        else:
            add_piggy_transaction(self.account_id, date_str, self.desc_var.get().strip(),
                                  weight, self.dir_var.get(), spot, self.note_var.get().strip(),
                                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.parent._build_detail()
        self.parent.refresh()
        self.destroy()

    def delete(self):
        if msgbox.askyesno(fa("حذف"), fa("این معامله حذف شود؟")):
            delete_piggy_transaction(self.trans_id)
            self.parent._build_detail()
            self.parent.refresh()
            self.destroy()
