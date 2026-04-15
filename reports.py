"""
reports.py — Body Armor DBS
Generates Report 1, 2, 3 in Tkinter Treeview windows.
Each window includes: title, summary metrics, scrollable table,
sortable columns, export-to-CSV button, and refresh button.
"""

import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from db_connect import get_connection



def _make_treeview(parent, columns, col_widths=None):
    frame = tk.Frame(parent)
    frame.pack(fill='both', expand=True, padx=8, pady=4)

    tree = ttk.Treeview(frame, columns=columns, show='headings')
    vsb  = ttk.Scrollbar(frame, orient='vertical',   command=tree.yview)
    hsb  = ttk.Scrollbar(frame, orient='horizontal',  command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky='nsew')
    vsb .grid(row=0, column=1, sticky='ns')
    hsb .grid(row=1, column=0, sticky='ew')
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    for i, col in enumerate(columns):
        w = (col_widths[i] if col_widths else 110)
        tree.heading(col, text=col,
                     command=lambda c=col, t=tree: _sort_column(t, c, False))
        tree.column(col, width=w, anchor='w', minwidth=40)

    tree.tag_configure('odd',  background='#F0F4FC')
    tree.tag_configure('even', background='#FFFFFF')
    return tree


def _sort_column(tree, col, reverse):
    """Click-to-sort column header."""
    data = [(tree.set(child, col), child) for child in tree.get_children('')]
    try:
        data.sort(key=lambda x: float(x[0]) if x[0] not in ('', '-') else -999999,
                  reverse=reverse)
    except ValueError:
        data.sort(reverse=reverse)
    for index, (_, child) in enumerate(data):
        tree.move(child, '', index)
        tags = ['odd' if index % 2 else 'even']
        existing = list(tree.item(child, 'tags'))
        for t in existing:
            if t not in ('odd', 'even'):
                tags.append(t)
        tree.item(child, tags=tuple(tags))
    tree.heading(col, command=lambda: _sort_column(tree, col, not reverse))


def _export_csv(tree, columns, default_name='report.csv'):
    path = filedialog.asksaveasfilename(
        defaultextension='.csv',
        filetypes=[('CSV files', '*.csv'), ('All files', '*.*')],
        initialfile=default_name,
        title='Export report to CSV'
    )
    if not path:
        return
    try:
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            for child in tree.get_children():
                writer.writerow(tree.item(child, 'values'))
        messagebox.showinfo('Export successful', f'Report saved to:\n{path}')
    except Exception as e:
        messagebox.showerror('Export error', str(e))


def _metric_row(parent, metrics):
    frm = tk.Frame(parent, bg='#EEF2FA', padx=8, pady=6)
    frm.pack(fill='x', padx=8, pady=(0, 4))
    for lbl, val in metrics:
        box = tk.Frame(frm, bg='#FFFFFF', padx=10, pady=4,
                       relief='solid', bd=1)
        box.pack(side='left', padx=6)
        tk.Label(box, text=str(val),
                 font=('Arial', 14, 'bold'), fg='#1F3864',
                 bg='#FFFFFF').pack()
        tk.Label(box, text=lbl,
                 font=('Arial', 8), fg='#666',
                 bg='#FFFFFF').pack()


def _btn_row(parent, tree, columns, csv_name, refresh_fn=None):
    frm = tk.Frame(parent)
    frm.pack(fill='x', padx=8, pady=(0, 6))
    if refresh_fn:
        tk.Button(frm, text='Refresh',
                  command=refresh_fn, width=12).pack(side='left', padx=4)
    tk.Button(frm, text='Export CSV',
              command=lambda: _export_csv(tree, columns, csv_name),
              bg='#2E5496', fg='white', width=14).pack(side='left', padx=4)


def _status_bar(parent, text_var):
    lbl = tk.Label(parent, textvariable=text_var,
                   font=('Arial', 8), fg='#666', anchor='w')
    lbl.pack(fill='x', padx=10, pady=(0, 4))


# Report 1 — Inventory Status

SQL_R1 = """
SELECT
    ba.productID                                          AS 'ID',
    ba.serialNumber                                       AS 'Serial',
    am.modelName                                          AS 'Model',
    mf.brandName                                          AS 'Manufacturer',
    am.protectionLevel                                    AS 'Level',
    ba.conditionStatus                                    AS 'Status',
    ba.productionDate                                     AS 'ProdDate',
    DATE_ADD(ba.productionDate,
             INTERVAL am.warrantyYears YEAR)              AS 'ExpiryDate',
    DATEDIFF(
        DATE_ADD(ba.productionDate,
                 INTERVAL am.warrantyYears YEAR),
        CURDATE())                                        AS 'DaysLeft',
    b.batchNumber                                         AS 'Batch',
    b.unitCost                                            AS 'Cost',
    ba.inspectionDate                                     AS 'Inspected'
FROM      bodyarmor  ba
JOIN      armormodel am ON ba.modelID          = am.modelID
JOIN      manufacturer mf ON am.manufacturerID = mf.manufacturerID
LEFT JOIN (
    SELECT b1.modelID, b1.batchNumber, b1.unitCost, b1.deliveryDate
    FROM   batch b1
    WHERE  b1.deliveryDate = (
        SELECT MAX(b2.deliveryDate) FROM batch b2 WHERE b2.modelID = b1.modelID
    )
) b ON ba.modelID = b.modelID
ORDER BY  ba.conditionStatus, am.modelName
"""

COLS_R1   = ('ID', 'Serial', 'Model', 'Manufacturer', 'Level', 'Status',
              'ProdDate', 'ExpiryDate', 'DaysLeft', 'Batch', 'Cost', 'Inspected')
WIDTHS_R1 = (50, 160, 200, 180, 90, 110, 100, 100, 80, 130, 80, 100)


def show_inventory_report(root):
    win = tk.Toplevel(root)
    win.title('Report 1 - Inventory Status Report')
    win.geometry('1200x520')

    tk.Label(win, text='Inventory Status Report',
             font=('Arial', 14, 'bold'), fg='#1F3864').pack(pady=(12, 2))
    tk.Label(win, text='Tasks T1, T2  |  Stakeholders: S1 Inventory Clerk, S2 QC Inspector',
             font=('Arial', 9), fg='#555').pack()

    status_var = tk.StringVar(value='Loading...')

    tree = _make_treeview(win, COLS_R1, WIDTHS_R1)
    tree.tag_configure('Expired', foreground='#8B0000')
    tree.tag_configure('Damaged', foreground='#B05000')
    tree.tag_configure('New',     foreground='#1A6B1A')

    _status_bar(win, status_var)

    metric_holder = tk.Frame(win)
    metric_holder.pack(fill='x')

    def _load():
        for w in metric_holder.winfo_children():
            w.destroy()
        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(SQL_R1)
            rows = cur.fetchall()
            tree.delete(*tree.get_children())
            for i, row in enumerate(rows):
                tags = ['odd' if i % 2 else 'even']
                cond = str(row[5]) if row[5] else ''
                if cond in ('Expired', 'Damaged', 'New'):
                    tags.append(cond)
                tree.insert('', 'end',
                            values=[str(v) if v is not None else '' for v in row],
                            tags=tuple(tags))
            total   = len(rows)
            new_c   = sum(1 for r in rows if r[5] == 'New')
            expired = sum(1 for r in rows if r[5] == 'Expired')
            damaged = sum(1 for r in rows if r[5] == 'Damaged')
            used    = sum(1 for r in rows if r[5] == 'Used')
            # draw metric boxes inside holder
            frm = tk.Frame(metric_holder, bg='#EEF2FA', padx=8, pady=6)
            frm.pack(fill='x', padx=8, pady=(0, 4))
            for lbl, val in [('Total units', total), ('New', new_c),
                              ('Used', used), ('Damaged', damaged),
                              ('Expired', expired)]:
                box = tk.Frame(frm, bg='#FFFFFF', padx=10, pady=4,
                               relief='solid', bd=1)
                box.pack(side='left', padx=6)
                tk.Label(box, text=str(val),
                         font=('Arial', 14, 'bold'), fg='#1F3864',
                         bg='#FFFFFF').pack()
                tk.Label(box, text=lbl, font=('Arial', 8), fg='#666',
                         bg='#FFFFFF').pack()
            status_var.set(
                f'{total} units displayed  |  '
                'Green = New  |  Orange = Damaged  |  Red = Expired  |  '
                'Click column header to sort')
        except Exception as e:
            messagebox.showerror('Query Error', str(e))
        finally:
            cur.close(); conn.close()

    _load()
    _btn_row(win, tree, COLS_R1, 'inventory_status.csv', _load)


# Report 2 — Certification Compliance 

SQL_R2 = """
SELECT
    am.modelID                                            AS 'ModelID',
    am.modelName                                          AS 'Model',
    amc.certificationCode                                 AS 'CertCode',
    c.standardName                                        AS 'Standard',
    am.protectionLevel                                    AS 'Level',
    amc.verificationDate                                  AS 'VerifDate',
    IF(amc.isValid = 1, 'Valid', 'Lapsed')               AS 'CertStatus',
    COUNT(ba.productID)                                   AS 'TotalUnits',
    SUM(CASE
          WHEN ba.conditionStatus NOT IN ('Expired','Decommissioned')
          THEN 1 ELSE 0
        END)                                              AS 'ActiveUnits'
FROM      armormodel              am
JOIN      armormodelcertification amc ON am.modelID           = amc.modelID
JOIN      certification            c  ON amc.certificationCode = c.certificationCode
LEFT JOIN bodyarmor               ba  ON am.modelID            = ba.modelID
GROUP BY  am.modelID, am.modelName, amc.certificationCode,
          c.standardName, am.protectionLevel,
          amc.verificationDate, amc.isValid
ORDER BY  am.modelID, amc.certificationCode
"""

COLS_R2   = ('ModelID', 'Model', 'CertCode', 'Standard', 'Level',
              'VerifDate', 'CertStatus', 'TotalUnits', 'ActiveUnits')
WIDTHS_R2 = (70, 200, 100, 280, 90, 100, 90, 80, 90)


def show_compliance_report(root):
    win = tk.Toplevel(root)
    win.title('Report 2 - Certification Compliance Report')
    win.geometry('1100x500')

    tk.Label(win, text='Certification Compliance Report',
             font=('Arial', 14, 'bold'), fg='#1F3864').pack(pady=(12, 2))
    tk.Label(win, text='Task T3  |  Stakeholder: S2 QC Inspector',
             font=('Arial', 9), fg='#555').pack()

    status_var = tk.StringVar(value='Loading...')

    tree = _make_treeview(win, COLS_R2, WIDTHS_R2)
    tree.tag_configure('lapsed', foreground='#A00000')

    _status_bar(win, status_var)

    metric_holder = tk.Frame(win)
    metric_holder.pack(fill='x')

    def _load():
        for w in metric_holder.winfo_children():
            w.destroy()
        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(SQL_R2)
            rows = cur.fetchall()
            tree.delete(*tree.get_children())
            lapsed = 0
            for i, row in enumerate(rows):
                tags = ['odd' if i % 2 else 'even']
                if row[6] == 'Lapsed':
                    tags.append('lapsed')
                    lapsed += 1
                tree.insert('', 'end',
                            values=[str(v) if v is not None else '' for v in row],
                            tags=tuple(tags))
            frm = tk.Frame(metric_holder, bg='#EEF2FA', padx=8, pady=6)
            frm.pack(fill='x', padx=8, pady=(0, 4))
            for lbl, val in [('Total records', len(rows)),
                              ('Valid', len(rows) - lapsed),
                              ('Lapsed', lapsed)]:
                box = tk.Frame(frm, bg='#FFFFFF', padx=10, pady=4,
                               relief='solid', bd=1)
                box.pack(side='left', padx=6)
                tk.Label(box, text=str(val),
                         font=('Arial', 14, 'bold'), fg='#1F3864',
                         bg='#FFFFFF').pack()
                tk.Label(box, text=lbl, font=('Arial', 8), fg='#666',
                         bg='#FFFFFF').pack()
            status_var.set(
                f'{len(rows)} records  |  Lapsed rows in red  |  Click header to sort')
        except Exception as e:
            messagebox.showerror('Query Error', str(e))
        finally:
            cur.close(); conn.close()

    _load()
    _btn_row(win, tree, COLS_R2, 'certification_compliance.csv', _load)


# Report 3 — Equipment Readiness 

SQL_R3 = """
SELECT
    am.modelName                                          AS 'Model',
    am.protectionLevel                                    AS 'Level',
    COUNT(ba.productID)                                   AS 'Total',
    SUM(ba.conditionStatus = 'New')                      AS 'New',
    SUM(ba.conditionStatus = 'Used')                     AS 'Used',
    SUM(ba.conditionStatus = 'Damaged')                  AS 'Damaged',
    SUM(ba.conditionStatus = 'Expired')                  AS 'Expired',
    SUM(ba.conditionStatus = 'Decommissioned')           AS 'Decomm',
    ROUND(AVG(
        DATEDIFF(
            DATE_ADD(ba.productionDate,
                     INTERVAL am.warrantyYears YEAR),
            CURDATE()
        )
    ), 0)                                                 AS 'AvgDaysLeft'
FROM  armormodel am
LEFT JOIN bodyarmor ba ON am.modelID = ba.modelID
GROUP BY am.modelID, am.modelName, am.protectionLevel
ORDER BY COUNT(ba.productID) DESC, am.modelName
"""

COLS_R3   = ('Model', 'Level', 'Total', 'New', 'Used',
              'Damaged', 'Expired', 'Decomm', 'AvgDaysLeft')
WIDTHS_R3 = (220, 100, 70, 60, 60, 80, 75, 75, 100)


def show_readiness_report(root):
    win = tk.Toplevel(root)
    win.title('Report 3 - Equipment Readiness Report')
    win.geometry('960x480')

    tk.Label(win, text='Equipment Readiness Report',
             font=('Arial', 14, 'bold'), fg='#1F3864').pack(pady=(12, 2))
    tk.Label(win, text='Task T4  |  Stakeholders: Procurement Officer, Field Commander',
             font=('Arial', 9), fg='#555').pack()

    status_var = tk.StringVar(value='Loading...')

    tree = _make_treeview(win, COLS_R3, WIDTHS_R3)
    tree.tag_configure('has_expired', foreground='#8B0000')
    tree.tag_configure('no_units',    foreground='#AAAAAA')

    _status_bar(win, status_var)

    metric_holder = tk.Frame(win)
    metric_holder.pack(fill='x')

    def _load():
        for w in metric_holder.winfo_children():
            w.destroy()
        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(SQL_R3)
            rows = cur.fetchall()
            tree.delete(*tree.get_children())
            total_units = 0
            for i, row in enumerate(rows):
                tags = ['odd' if i % 2 else 'even']
                expired_c = row[6]
                unit_c    = row[2]
                if expired_c and int(expired_c) > 0:
                    tags.append('has_expired')
                if not unit_c or int(unit_c) == 0:
                    tags.append('no_units')
                tree.insert('', 'end',
                            values=[str(v) if v is not None else '-' for v in row],
                            tags=tuple(tags))
                if unit_c:
                    total_units += int(unit_c)
            frm = tk.Frame(metric_holder, bg='#EEF2FA', padx=8, pady=6)
            frm.pack(fill='x', padx=8, pady=(0, 4))
            for lbl, val in [('Models', len(rows)),
                              ('Total units', total_units)]:
                box = tk.Frame(frm, bg='#FFFFFF', padx=10, pady=4,
                               relief='solid', bd=1)
                box.pack(side='left', padx=6)
                tk.Label(box, text=str(val),
                         font=('Arial', 14, 'bold'), fg='#1F3864',
                         bg='#FFFFFF').pack()
                tk.Label(box, text=lbl, font=('Arial', 8), fg='#666',
                         bg='#FFFFFF').pack()
            status_var.set(
                f'{len(rows)} models  |  Red = has Expired units  |  '
                'Grey = no units  |  Click column header to sort')
        except Exception as e:
            messagebox.showerror('Query Error', str(e))
        finally:
            cur.close(); conn.close()

    _load()
    _btn_row(win, tree, COLS_R3, 'equipment_readiness.csv', _load)
