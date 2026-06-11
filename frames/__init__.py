# این فایل importهای راحت‌تر بخش‌های برنامه را تعریف می‌کند
# به طوری که از بیرون بتوان با "from frames import ..." استفاده کرد

from .registration import RegistrationFrame
# فریم ثبت معامله
from .search import SearchFrame
# فریم جستجو
from .ledger import LedgerFrame
# فریم حساب دفتری
from .open_trades import OpenTradesFrame
# فریم معاملات باز
from .abshodeh import AbshodehFrame
# فریم معاملات آبشده
from .balance import BalanceFrame
# فریم بیلان
from .piggy import PiggyFrame
# فریم قلک طلا
from .export import ExportFrame

from .transaction_edit import TransactionEditDialog
