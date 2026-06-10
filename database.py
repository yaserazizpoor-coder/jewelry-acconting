# -*- coding: utf-8 -*-
import sqlite3

DB_NAME = 'gold_trades.db'

# ترتیب ستون‌های جدول معاملات (برای ساخت رکورد در فرم‌ها)
TRANSACTION_COLUMNS = (
    "date", "transaction_type", "customer_name", "gold_description",
    "weight", "weight_paid", "weight_received", "spot_price", "final_price",
    "fee", "profit_fee", "price_per_gram", "item_profit", "transaction_profit",
    "timestamp", "group_id", "status",
)

# اندیس ستون‌ها در ردیف خروجی SELECT * (id در ابتدا اضافه می‌شود)
COL = {
    "id": 0, "date": 1, "transaction_type": 2, "customer_name": 3,
    "gold_description": 4, "weight": 5, "weight_paid": 6, "weight_received": 7,
    "spot_price": 8, "final_price": 9, "fee": 10, "profit_fee": 11,
    "price_per_gram": 12, "item_profit": 13, "transaction_profit": 14,
    "timestamp": 15, "group_id": 16, "status": 17,
}

ABSHODEH_TYPES = ("خرید آبشده", "فروش آبشده")


def _connect():
    return sqlite3.connect(DB_NAME)


def _column_names(cursor, table):
    cursor.execute(f"PRAGMA table_info({table})")
    return [r[1] for r in cursor.fetchall()]


def init_db():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            transaction_type TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            gold_description TEXT,
            weight REAL,
            weight_paid REAL,
            weight_received REAL,
            spot_price REAL,
            final_price REAL,
            fee REAL,
            profit_fee REAL,
            price_per_gram REAL,
            item_profit REAL,
            transaction_profit REAL,
            timestamp TEXT,
            group_id TEXT,
            status TEXT DEFAULT 'complete'
        )
    ''')

    # ---- مهاجرت دیتابیس‌های قدیمی (افزودن ستون‌های جدید در صورت نبود) ----
    existing = _column_names(cursor, "transactions")
    if "group_id" not in existing:
        cursor.execute("ALTER TABLE transactions ADD COLUMN group_id TEXT")
    if "status" not in existing:
        cursor.execute("ALTER TABLE transactions ADD COLUMN status TEXT DEFAULT 'complete'")

    # برای رکوردهای قدیمی که group_id ندارند، شناسهٔ منحصربه‌فرد بر اساس id می‌سازیم
    cursor.execute("UPDATE transactions SET group_id = 'legacy-' || id WHERE group_id IS NULL OR group_id = ''")
    cursor.execute("UPDATE transactions SET status = 'complete' WHERE status IS NULL OR status = ''")

    # ---- جداول قلک طلا ----
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS app_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    defaults = {
        'autosave_enabled': '0',
        'confirm_incomplete_trades': '1',
        'default_export_format': 'Excel',
    }
    for key, value in defaults.items():
        cursor.execute('INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)', (key, value))

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS piggy_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            note TEXT,
            created_at TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS piggy_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            date TEXT,
            description TEXT,
            weight REAL,
            direction TEXT,          -- 'in' = افزوده به قلک، 'out' = برداشت از قلک
            spot_price REAL,
            note TEXT,
            timestamp TEXT,
            FOREIGN KEY (account_id) REFERENCES piggy_accounts(id)
        )
    ''')

    conn.commit()
    conn.close()


# =====================================================================
# معاملات
# =====================================================================
def insert_transaction(record):
    """record باید با ترتیب TRANSACTION_COLUMNS باشد (۱۷ مقدار)."""
    conn = _connect()
    cursor = conn.cursor()
    placeholders = ", ".join(["?"] * len(TRANSACTION_COLUMNS))
    cols = ", ".join(TRANSACTION_COLUMNS)
    cursor.execute(f'INSERT INTO transactions ({cols}) VALUES ({placeholders})', record)
    conn.commit()
    conn.close()


def get_all_transactions():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_transactions_by_group(group_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions WHERE group_id = ? ORDER BY id ASC', (group_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_transaction_by_id(trans_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions WHERE id = ?', (trans_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def get_cumulative_profit():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT SUM(transaction_profit) FROM transactions')
    total = cursor.fetchone()[0]
    conn.close()
    return total if total is not None else 0.0


def search_transactions(search_term):
    """جست‌وجو در همهٔ فیلدهای مهم: تاریخ، نام، شرح طلا، نوع معامله و اعداد."""
    conn = _connect()
    cursor = conn.cursor()
    like = f'%{search_term}%'
    cursor.execute('''
        SELECT * FROM transactions
        WHERE date LIKE ?
           OR customer_name LIKE ?
           OR gold_description LIKE ?
           OR transaction_type LIKE ?
           OR CAST(weight AS TEXT) LIKE ?
           OR CAST(spot_price AS TEXT) LIKE ?
           OR CAST(final_price AS TEXT) LIKE ?
           OR CAST(transaction_profit AS TEXT) LIKE ?
        ORDER BY id DESC
    ''', (like, like, like, like, like, like, like, like))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_last_transaction_by_type(transaction_type):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT spot_price, price_per_gram, customer_name, weight, final_price
        FROM transactions
        WHERE transaction_type = ?
        ORDER BY id DESC LIMIT 1
    ''', (transaction_type,))
    row = cursor.fetchone()
    conn.close()
    return row


def get_last_sell_customer_name():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT customer_name FROM transactions
        WHERE transaction_type = "فروش ویترین"
        ORDER BY id DESC LIMIT 1
    ''')
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None


def get_last_transaction_date():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT date FROM transactions ORDER BY id DESC LIMIT 1')
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None


# =====================================================================
# گروه‌ها / وضعیت‌ها (حساب دفتری، معاملات باز)
# =====================================================================
def _group_summaries(where_status=None):
    """خلاصهٔ هر گروه معامله را برمی‌گرداند."""
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()

    groups = {}
    order = []
    for r in rows:
        gid = r[COL["group_id"]]
        if gid not in groups:
            groups[gid] = []
            order.append(gid)
        groups[gid].append(r)

    summaries = []
    for gid in order:
        items = groups[gid]
        status = items[0][COL["status"]]
        if where_status and status != where_status:
            continue
        date = items[0][COL["date"]]
        # نام نمایندهٔ گروه: اولین نام غیرخالی
        name = ""
        for it in items:
            if it[COL["customer_name"]]:
                name = it[COL["customer_name"]]
                break
        types = [it[COL["transaction_type"]] for it in items]
        total_profit = sum((it[COL["transaction_profit"]] or 0) for it in items)
        has_abshodeh = any(t in ABSHODEH_TYPES for t in types)
        only_tabdil = all(t == "تبدیل" for t in types)
        buy_total, sell_total = _group_buy_sell_totals(items)
        summaries.append({
            "group_id": gid,
            "date": date,
            "name": name,
            "types": types,
            "items": items,
            "status": status,
            "total_profit": total_profit,
            "has_abshodeh": has_abshodeh,
            "only_tabdil": only_tabdil,
            "buy_total": buy_total,
            "sell_total": sell_total,
            "balanced": abs(buy_total - sell_total) < 1,
        })
    return summaries


def _group_buy_sell_totals(items):
    """جمع قیمت نهایی خریدها و فروش‌ها در یک گروه (تبدیل کنار گذاشته می‌شود)."""
    buy_total = 0.0
    sell_total = 0.0
    for it in items:
        t = it[COL["transaction_type"]]
        fp = it[COL["final_price"]] or 0
        if t in ("خرید ویترین", "خرید آبشده"):
            buy_total += fp
        elif t in ("فروش ویترین", "فروش آبشده"):
            sell_total += fp
    return buy_total, sell_total


def get_incomplete_groups():
    """معاملات ناقص (حساب دفتری)."""
    return _group_summaries(where_status="incomplete")


def get_open_trade_groups():
    """معاملات باز: گروه‌هایی که هیچ آبشده‌ای برایشان ثبت نشده (بجز گروه‌های صرفاً تبدیل)."""
    result = []
    for g in _group_summaries():
        if g["only_tabdil"]:
            continue
        if g["has_abshodeh"]:
            continue
        result.append(g)
    return result


def get_abshodeh_transactions():
    """همهٔ ردیف‌های آبشده (خرید آبشده و فروش آبشده)."""
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM transactions
        WHERE transaction_type IN ("خرید آبشده", "فروش آبشده")
        ORDER BY id DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_group_status(group_id, status):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('UPDATE transactions SET status = ? WHERE group_id = ?', (status, group_id))
    conn.commit()
    conn.close()


def update_transaction_fields(trans_id, fields):
    """fields: dict از نام ستون به مقدار."""
    if not fields:
        return
    conn = _connect()
    cursor = conn.cursor()
    sets = ", ".join([f"{k} = ?" for k in fields])
    values = list(fields.values()) + [trans_id]
    cursor.execute(f'UPDATE transactions SET {sets} WHERE id = ?', values)
    conn.commit()
    conn.close()


def delete_transaction(trans_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transactions WHERE id = ?', (trans_id,))
    conn.commit()
    conn.close()


def delete_transaction_group(group_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transactions WHERE group_id = ?', (group_id,))
    conn.commit()
    conn.close()


# =====================================================================
# بیلان (سود در بازهٔ زمانی) — تاریخ‌ها به‌صورت رشتهٔ شمسی YYYY-MM-DD
# مقایسهٔ رشته‌ای این فرمت با ترتیب زمانی یکسان است.
# =====================================================================
def get_profit_in_range(start_date, end_date):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT SUM(transaction_profit) FROM transactions
        WHERE date >= ? AND date <= ?
    ''', (start_date, end_date))
    total = cursor.fetchone()[0]
    conn.close()
    return total if total is not None else 0.0


def get_transactions_in_range(start_date, end_date):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM transactions
        WHERE date >= ? AND date <= ?
        ORDER BY id DESC
    ''', (start_date, end_date))
    rows = cursor.fetchall()
    conn.close()
    return rows


# =====================================================================
# قلک طلا
# =====================================================================
def create_piggy_account(name, phone, note, created_at):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO piggy_accounts (name, phone, note, created_at)
        VALUES (?, ?, ?, ?)
    ''', (name, phone, note, created_at))
    account_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return account_id


def get_all_piggy_accounts():
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM piggy_accounts ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    return rows


def search_piggy_accounts(term):
    conn = _connect()
    cursor = conn.cursor()
    like = f'%{term}%'
    cursor.execute('''
        SELECT * FROM piggy_accounts
        WHERE name LIKE ? OR phone LIKE ? OR note LIKE ?
        ORDER BY id DESC
    ''', (like, like, like))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_piggy_account(account_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM piggy_accounts WHERE id = ?', (account_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def update_piggy_account(account_id, name, phone, note):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE piggy_accounts SET name = ?, phone = ?, note = ? WHERE id = ?
    ''', (name, phone, note, account_id))
    conn.commit()
    conn.close()


def delete_piggy_account(account_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM piggy_transactions WHERE account_id = ?', (account_id,))
    cursor.execute('DELETE FROM piggy_accounts WHERE id = ?', (account_id,))
    conn.commit()
    conn.close()


def add_piggy_transaction(account_id, date, description, weight, direction, spot_price, note, timestamp):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO piggy_transactions
        (account_id, date, description, weight, direction, spot_price, note, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (account_id, date, description, weight, direction, spot_price, note, timestamp))
    conn.commit()
    conn.close()


def get_piggy_transactions(account_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM piggy_transactions WHERE account_id = ? ORDER BY id DESC', (account_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_piggy_transaction(trans_id, date, description, weight, direction, spot_price, note):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE piggy_transactions
        SET date = ?, description = ?, weight = ?, direction = ?, spot_price = ?, note = ?
        WHERE id = ?
    ''', (date, description, weight, direction, spot_price, note, trans_id))
    conn.commit()
    conn.close()


def delete_piggy_transaction(trans_id):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM piggy_transactions WHERE id = ?', (trans_id,))
    conn.commit()
    conn.close()


def get_piggy_balance(account_id):
    """موجودی وزنی قلک = مجموع وزن‌های افزوده منهای برداشت‌ها."""
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT
            COALESCE(SUM(CASE WHEN direction = 'in' THEN weight ELSE 0 END), 0)
          - COALESCE(SUM(CASE WHEN direction = 'out' THEN weight ELSE 0 END), 0)
        FROM piggy_transactions WHERE account_id = ?
    ''', (account_id,))
    bal = cursor.fetchone()[0]
    conn.close()
    return bal if bal is not None else 0.0


# =====================================================================
# settings
# =====================================================================
def get_setting(key, default=None):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM app_settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else default


def set_setting(key, value):
    conn = _connect()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO app_settings (key, value) VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    ''', (key, str(value)))
    conn.commit()
    conn.close()


def get_bool_setting(key, default=False):
    value = get_setting(key, '1' if default else '0')
    return str(value).strip().lower() in ('1', 'true', 'yes', 'on')


def set_bool_setting(key, enabled):
    set_setting(key, '1' if enabled else '0')
