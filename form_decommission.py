import tkinter as tk
from tkinter import ttk, messagebox
from db_connect import get_connection


def _fetch_units():
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT ba.productID, ba.serialNumber, am.modelName,
               ba.conditionStatus, ba.inspectionDate
        FROM   bodyarmor ba
        JOIN   armormodel am ON ba.modelID = am.modelID
        ORDER  BY ba.productID
    """)
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


class DecommissionForm:
    def __init__(self, root):
        self.root = root
        self.root.title('Form 4 — Decommission Unit (T4)')
        self.root.resizable(False, False)

        try:
            self._units = _fetch_units()
        except Exception as e:
            messagebox.showerror('DB Error', f'Cannot load units:\n{e}')
            self._units = []

        self._build_ui()

    def _build_ui(self):
        PAD = dict(padx=14, pady=6)

        tk.Label(self.root, text='Decommission Body-Armor Unit',
                 font=('Arial', 13, 'bold'), fg='#8B0000').grid(
            row=0, column=0, columnspan=2, pady=(12, 6))

        tk.Label(self.root, text='Select Unit:').grid(
            row=1, column=0, sticky='w', **PAD)
        unit_labels = [
            f"ID {pid} | {sn} | {mn} [{cs}]"
            for pid, sn, mn, cs, _ in self._units
        ]
        self.unit_var = tk.StringVar()
        self.unit_cb  = ttk.Combobox(self.root, textvariable=self.unit_var,
                                      values=unit_labels, state='readonly', width=48)
        self.unit_cb.grid(row=1, column=1, sticky='w', **PAD)
        if unit_labels:
            self.unit_cb.current(0)
        self.unit_cb.bind('<<ComboboxSelected>>', self._on_unit_select)

        # Preview panel
        preview_frame = tk.LabelFrame(self.root, text='Unit Details',
                                       padx=10, pady=8, fg='#555')
        preview_frame.grid(row=2, column=0, columnspan=2,
                            padx=14, pady=8, sticky='we')

        fields = [
            ('Product ID:',      'lbl_pid'),
            ('Serial Number:',   'lbl_sn'),
            ('Model:',           'lbl_model'),
            ('Current Status:',  'lbl_status'),
            ('Last Inspection:', 'lbl_insp'),
        ]
        self._preview_vars = {}
        for i, (lbl_text, attr) in enumerate(fields):
            tk.Label(preview_frame, text=lbl_text,
                     width=16, anchor='w').grid(row=i, column=0, sticky='w')
            var = tk.StringVar(value='—')
            lbl = tk.Label(preview_frame, textvariable=var,
                           anchor='w', fg='#222', width=36)
            lbl.grid(row=i, column=1, sticky='w')
            self._preview_vars[attr] = var

        self._on_unit_select()

        tk.Label(self.root,
                 text='⚠  This operation permanently deletes the unit from the database.',
                 fg='#8B0000', font=('Arial', 9, 'italic')).grid(
            row=3, column=0, columnspan=2, padx=14)

        btn_frame = tk.Frame(self.root)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=14)

        tk.Button(btn_frame, text='🔄  Refresh List',
                  command=self._refresh,
                  width=16).pack(side='left', padx=8)

        tk.Button(btn_frame, text='🗑  Confirm Delete',
                  command=self.submit,
                  bg='#8B0000', fg='white',
                  font=('Arial', 11, 'bold'),
                  width=18, cursor='hand2').pack(side='left', padx=8)

    def _on_unit_select(self, *_):
        """Fill the preview panel from the selected unit's data."""
        sel = self.unit_var.get()
        if not sel:
            return
        pid = int(sel.split(' | ')[0].replace('ID ', '').strip())
        for prod_id, sn, mn, cs, insp in self._units:
            if prod_id == pid:
                self._preview_vars['lbl_pid'].set(str(prod_id))
                self._preview_vars['lbl_sn'].set(sn)
                self._preview_vars['lbl_model'].set(mn)
                self._preview_vars['lbl_status'].set(cs)
                self._preview_vars['lbl_insp'].set(str(insp) if insp else '—')
                break

    def _refresh(self):
        try:
            self._units = _fetch_units()
        except Exception as e:
            messagebox.showerror('DB Error', str(e)); return

        unit_labels = [
            f"ID {pid} | {sn} | {mn} [{cs}]"
            for pid, sn, mn, cs, _ in self._units
        ]
        self.unit_cb['values'] = unit_labels
        if unit_labels:
            self.unit_cb.current(0)
            self._on_unit_select()

    def submit(self):
        sel = self.unit_var.get()
        if not sel:
            messagebox.showwarning('Validation', 'Please select a unit.'); return

        pid = int(sel.split(' | ')[0].replace('ID ', '').strip())
        sn  = self._preview_vars['lbl_sn'].get()
        mn  = self._preview_vars['lbl_model'].get()

        confirmed = messagebox.askyesno(
            'Confirm Decommission',
            f'Permanently delete unit:\n\n'
            f'  ID: {pid}\n'
            f'  Serial: {sn}\n'
            f'  Model: {mn}\n\n'
            f'This cannot be undone!'
        )
        if not confirmed:
            return

        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute("DELETE FROM bodyarmor WHERE productID = %s", (pid,))
            if cur.rowcount == 0:
                messagebox.showwarning('Not Found',
                    f'No unit found with productID={pid}.')
            else:
                conn.commit()
                messagebox.showinfo(
                    'Decommissioned ✔',
                    f'Unit ID {pid} ({sn}) has been permanently removed.'
                )
                self._refresh()

        except Exception as e:
            conn.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            cur.close()
            conn.close()
