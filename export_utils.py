# -*- coding: utf-8 -*-
import csv
from datetime import datetime
from database import get_all_transactions, COL

HEADERS = [
    "شناسه", "تاریخ", "نوع معامله", "نام مشتری", "شرح طلا", "وزن",
    "وزن پرداختی", "وزن دریافتی", "مظنه", "قیمت نهایی", "اجرت", "سود اجرت",
    "قیمت هر گرم", "سود/زیان تفکیکی", "سود/زیان معامله", "زمان ثبت", "گروه", "وضعیت",
]


def _rows():
    return [["" if value is None else value for value in row] for row in get_all_transactions()]


def export_transactions(path, fmt):
    fmt = fmt.lower()
    if fmt == "csv":
        return export_csv(path)
    if fmt in ("excel", "xlsx"):
        return export_excel(path)
    if fmt == "pdf":
        return export_pdf(path)
    raise ValueError("\u0641\u0631\u0645\u062a \u062e\u0631\u0648\u062c\u06cc \u0646\u0627\u0645\u0639\u062a\u0628\u0631 \u0627\u0633\u062a")


def export_csv(path):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(_rows())
    return path


def export_excel(path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"
    ws.sheet_view.rightToLeft = True
    ws.append(HEADERS)
    for row in _rows():
        ws.append(row)

    header_fill = PatternFill("solid", fgColor="D9B24A")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="0E1117")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")
    for column in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column)
        ws.column_dimensions[get_column_letter(column[0].column)].width = min(max(max_len + 2, 10), 28)
    wb.save(path)
    return path


def export_pdf(path):
    try:
        from reportlab.lib.pagesizes import landscape, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
    except Exception:
        return _export_simple_pdf(path)

    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(path, pagesize=landscape(A4), rightMargin=18, leftMargin=18, topMargin=18, bottomMargin=18)
    rows = _rows()
    data = [HEADERS[:10]] + [[str(v) for v in row[:10]] for row in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9b24a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0e1117")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
    ]))
    doc.build([Paragraph("Gold Transactions", styles["Title"]), Spacer(1, 8), table])
    return path


def _pdf_escape(value):
    return str(value).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _export_simple_pdf(path):
    rows = _rows()
    lines = ["Gold Transactions Export", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ""]
    lines.append(" | ".join(["ID", "Date", "Type", "Customer", "Weight", "Spot", "Final", "Profit"]))
    for row in rows[:120]:
        lines.append(" | ".join(_pdf_escape(row[i]) for i in [COL["id"], COL["date"], COL["transaction_type"], COL["customer_name"], COL["weight"], COL["spot_price"], COL["final_price"], COL["transaction_profit"]]))

    objects = []
    content_lines = ["BT", "/F1 9 Tf", "40 560 Td"]
    for line in lines:
        content_lines.append(f"({_pdf_escape(line)}) Tj")
        content_lines.append("0 -12 Td")
    content_lines.append("ET")
    content = "\n".join(content_lines).encode("latin-1", "replace")
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n" + content + b"\nendstream")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{i} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf.extend(f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("ascii"))
    with open(path, "wb") as f:
        f.write(pdf)
    return path
