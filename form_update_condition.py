import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from db_connect import get_connection


def _fetch_units():
    """Returns list of (productID, serialNumber, modelName, conditionStatus)."""
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT ba.productID, ba.serialNumber, am.modelName, ba.conditionStatus
        FROM   bodyarmor ba
        JOIN   armormodel am ON ba.modelID = am.modelID
        ORDER  BY ba.productID
    """)
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


class UpdateConditionForm:
    STATUSES = ['New', 'Used', 'Damaged', 'Expired', 'Decommissioned']

    def __init__(self, root):
        self.root = root
        self.root.title('Form 2 — Update Condition Status (T2)')
        self.root.resizable(False, False)

        try:
            self._units = _fetch_units()
        except Exception as e:
            messagebox.showerror('DB Error', f'Cannot load units:\n{e}')
            self._units = []

        self._build_ui()

    def _build_ui(self):
        PAD = dict(padx=14, pady=6)

        tk.Label(self.root, text='Update Condition Status',
                 font=('Arial', 13, 'bold'), fg='#1F3864').grid(
            row=0, column=0, columnspan=2, pady=(12, 6))

        tk.Label(self.root, text='Select Unit:').grid(
            row=1, column=0, sticky='w', **PAD)
        unit_labels = [
            f"ID {pid} | {sn} | {mn} [{cs}]"
            for pid, sn, mn, cs in self._units
        ]
        self.unit_var = tk.StringVar()
        self.unit_cb  = ttk.Combobox(self.root, textvariable=self.unit_var,
                                      values=unit_labels, state='readonly', width=44)
        self.unit_cb.grid(row=1, column=1, sticky='w', **PAD)
        if unit_labels:
            self.unit_cb.current(0)
            self.unit_cb.bind('<<ComboboxSelected>>', self._on_unit_select)

        tk.Label(self.root, text='Current Status:').grid(
            row=2, column=0, sticky='w', **PAD)
        self.current_lbl = tk.Label(self.root, text='', fg='#555',
                                     font=('Arial', 10))
        self.current_lbl.grid(row=2, column=1, sticky='w', **PAD)
        self._on_unit_select()

        tk.Label(self.root, text='New Status:').grid(
            row=3, column=0, sticky='w', **PAD)
        self.status_var = tk.StringVar(value='Used')
        self.status_cb  = ttk.Combobox(self.root, textvariable=self.status_var,
                                        values=self.STATUSES,
                                        state='readonly', width=20)
        self.status_cb.grid(row=3, column=1, sticky='w', **PAD)

        tk.Label(self.root, text='Inspection Date:').grid(
            row=4, column=0, sticky='w', **PAD)
        self.insp_date = DateEntry(self.root, width=14, date_pattern='yyyy-mm-dd')
        self.insp_date.grid(row=4, column=1, sticky='w', **PAD)

        tk.Button(self.root, text='✔  Save Update',
                  command=self.submit,
                  bg='#2E5496', fg='white',
                  font=('Arial', 11, 'bold'),
                  width=20, cursor='hand2').grid(
            row=5, column=0, columnspan=2, pady=16)

    def _on_unit_select(self, *_):
        """Fill the 'Current Status' label when the user picks a unit."""
        sel = self.unit_var.get()
        if not sel:
            return
        pid = int(sel.split(' | ')[0].replace('ID ', '').strip())
        for prod_id, sn, mn, cs in self._units:
            if prod_id == pid:
                self.current_lbl.config(text=cs)
                break

    def submit(self):
        sel = self.unit_var.get()
        if not sel:
            messagebox.showwarning('Validation', 'Please select a unit.'); return

        pid        = int(sel.split(' | ')[0].replace('ID ', '').strip())
        new_status = self.status_var.get()
        insp_date  = self.insp_date.get_date().strftime('%Y-%m-%d')

        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(
                """UPDATE bodyarmor
                   SET    conditionStatus = %s,
                          inspectionDate  = %s
                   WHERE  productID = %s""",
                (new_status, insp_date, pid)
            )
            conn.commit()
            messagebox.showinfo(
                'Updated ✔',
                f'Unit ID {pid} → status: {new_status}\n'
                f'Inspection date: {insp_date}'
            )
            self._units = _fetch_units()
            unit_labels = [
                f"ID {p} | {s} | {m} [{c}]"
                for p, s, m, c in self._units
            ]
            self.unit_cb['values'] = unit_labels
            for idx, (p, *_) in enumerate(self._units):
                if p == pid:
                    self.unit_cb.current(idx)
                    self.current_lbl.config(text=new_status)
                    break

        except Exception as e:
            conn.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            cur.close()
            conn.close()
