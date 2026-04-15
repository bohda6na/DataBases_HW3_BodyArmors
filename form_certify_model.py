import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from db_connect import get_connection


def _fetch_models():
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        "SELECT modelID, modelName, protectionLevel FROM armormodel ORDER BY modelName"
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def _fetch_certifications():
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        "SELECT certificationCode, standardName FROM certification ORDER BY certificationCode"
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def _existing_cert(model_id: int, cert_code: str):
    """Returns (verificationDate, isValid) if the pair exists, else None."""
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        """SELECT verificationDate, isValid
           FROM   armormodelcertification
           WHERE  modelID = %s AND certificationCode = %s""",
        (model_id, cert_code)
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


class CertifyModelForm:
    def __init__(self, root):
        self.root = root
        self.root.title('Form 3 — Record Certification (T3)')
        self.root.resizable(False, False)

        try:
            self._models = _fetch_models()
            self._certs  = _fetch_certifications()
        except Exception as e:
            messagebox.showerror('DB Error', f'Cannot load data:\n{e}')
            self._models = []
            self._certs  = []

        self._build_ui()

    def _build_ui(self):
        PAD = dict(padx=14, pady=6)

        tk.Label(self.root, text='Record Certification Compliance',
                 font=('Arial', 13, 'bold'), fg='#1F3864').grid(
            row=0, column=0, columnspan=2, pady=(12, 6))

        tk.Label(self.root, text='Armor Model:').grid(
            row=1, column=0, sticky='w', **PAD)
        model_labels = [
            f"{mid} — {mn} ({pl})"
            for mid, mn, pl in self._models
        ]
        self.model_var = tk.StringVar()
        self.model_cb  = ttk.Combobox(self.root, textvariable=self.model_var,
                                       values=model_labels, state='readonly', width=36)
        self.model_cb.grid(row=1, column=1, sticky='w', **PAD)
        if model_labels:
            self.model_cb.current(0)
        self.model_cb.bind('<<ComboboxSelected>>', self._on_pair_change)

        tk.Label(self.root, text='Certification:').grid(
            row=2, column=0, sticky='w', **PAD)
        cert_labels = [f"{code} — {name}" for code, name in self._certs]
        self.cert_var = tk.StringVar()
        self.cert_cb  = ttk.Combobox(self.root, textvariable=self.cert_var,
                                      values=cert_labels, state='readonly', width=36)
        self.cert_cb.grid(row=2, column=1, sticky='w', **PAD)
        if cert_labels:
            self.cert_cb.current(0)
        self.cert_cb.bind('<<ComboboxSelected>>', self._on_pair_change)

        tk.Label(self.root, text='Existing Record:').grid(
            row=3, column=0, sticky='w', **PAD)
        self.existing_lbl = tk.Label(self.root, text='(none)',
                                      fg='#777', font=('Arial', 10))
        self.existing_lbl.grid(row=3, column=1, sticky='w', **PAD)

        tk.Label(self.root, text='Verification Date:').grid(
            row=4, column=0, sticky='w', **PAD)
        self.ver_date = DateEntry(self.root, width=14, date_pattern='yyyy-mm-dd')
        self.ver_date.grid(row=4, column=1, sticky='w', **PAD)

        tk.Label(self.root, text='Certification Status:').grid(
            row=5, column=0, sticky='w', **PAD)
        self.is_valid_var = tk.IntVar(value=1)
        frm = tk.Frame(self.root)
        frm.grid(row=5, column=1, sticky='w', **PAD)
        tk.Radiobutton(frm, text='✔  Valid',  variable=self.is_valid_var,
                       value=1, fg='#2A6E00').pack(side='left', padx=(0, 16))
        tk.Radiobutton(frm, text='✘  Lapsed', variable=self.is_valid_var,
                       value=0, fg='#A00000').pack(side='left')

        tk.Button(self.root, text='✔  Save Certification',
                  command=self.submit,
                  bg='#2E5496', fg='white',
                  font=('Arial', 11, 'bold'),
                  width=22, cursor='hand2').grid(
            row=6, column=0, columnspan=2, pady=16)

        self._on_pair_change()

    def _on_pair_change(self, *_):
        model_sel = self.model_var.get()
        cert_sel  = self.cert_var.get()
        if not model_sel or not cert_sel:
            return
        try:
            model_id  = int(model_sel.split(' — ')[0])
            cert_code = cert_sel.split(' — ')[0]
            rec = _existing_cert(model_id, cert_code)
            if rec:
                ver_date, is_valid = rec
                status_str = 'Valid' if is_valid else 'Lapsed'
                self.existing_lbl.config(
                    text=f'Last verified: {ver_date}  |  Status: {status_str}',
                    fg='#2A6E00' if is_valid else '#A00000'
                )
                self.is_valid_var.set(is_valid)
            else:
                self.existing_lbl.config(text='(none — will create new record)',
                                          fg='#777')
                self.is_valid_var.set(1)
        except Exception:
            pass

    def submit(self):
        model_sel = self.model_var.get()
        cert_sel  = self.cert_var.get()
        if not model_sel or not cert_sel:
            messagebox.showwarning('Validation', 'Select both a model and a certification.')
            return

        model_id  = int(model_sel.split(' — ')[0])
        cert_code = cert_sel.split(' — ')[0]
        ver_date  = self.ver_date.get_date().strftime('%Y-%m-%d')
        is_valid  = self.is_valid_var.get()

        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(
                """INSERT INTO armormodelcertification
                       (modelID, certificationCode, verificationDate, isValid)
                   VALUES (%s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE
                       verificationDate = VALUES(verificationDate),
                       isValid          = VALUES(isValid)""",
                (model_id, cert_code, ver_date, is_valid)
            )
            conn.commit()
            action = 'Updated' if cur.rowcount == 2 else 'Created'
            messagebox.showinfo(
                f'{action} ✔',
                f'Model ID {model_id} — {cert_code}\n'
                f'Verification date: {ver_date}\n'
                f'Status: {"Valid" if is_valid else "Lapsed"}'
            )
            self._on_pair_change()

        except Exception as e:
            conn.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            cur.close()
            conn.close()
