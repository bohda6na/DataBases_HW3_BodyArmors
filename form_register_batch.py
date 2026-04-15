import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from db_connect import get_connection



def _fetch_manufacturers():
    """Returns list of (manufacturerID, brandName) from DB."""
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT manufacturerID, brandName FROM manufacturer ORDER BY brandName")
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows

def _sku_exists(sku: str) -> bool:
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM armormodel WHERE SKU = %s", (sku,))
    n = cur.fetchone()[0]
    cur.close(); conn.close()
    return n > 0


class RegisterBatchForm:
    PROTECTION_LEVELS = [
        'NIJ-IIA', 'NIJ-II', 'NIJ-IIIA', 'NIJ-III', 'NIJ-IV', 'DSTU-8782'
    ]
    SIZES   = ['S', 'M', 'L', 'XL']
    WEIGHTS = [str(round(x * 0.05, 2)) for x in range(10, 121)]
    def __init__(self, root):
        self.root = root
        self.root.title('Form 1 — Register New Batch (T1)')
        self.root.resizable(False, False)

        try:
            self._manufacturers = _fetch_manufacturers()
        except Exception as e:
            messagebox.showerror('DB Error', f'Cannot load manufacturers:\n{e}')
            self._manufacturers = []

        self._build_ui()

    def _build_ui(self):
        PAD = dict(padx=12, pady=5)
        root = self.root

        tk.Label(root, text='Register New Body-Armor Batch',
                 font=('Arial', 13, 'bold'), fg='#1F3864').grid(
            row=0, column=0, columnspan=2, pady=(12, 6))

        tk.Label(root, text='── Model ──────────────────',
                 font=('Arial', 9), fg='grey').grid(
            row=1, column=0, columnspan=2, sticky='w', padx=12)

        tk.Label(root, text='Manufacturer:').grid(
            row=2, column=0, sticky='w', **PAD)
        self.mfr_var = tk.StringVar()
        mfr_labels   = [f"{mid} — {name}" for mid, name in self._manufacturers]
        self.mfr_cb  = ttk.Combobox(root, textvariable=self.mfr_var,
                                     values=mfr_labels, state='readonly', width=32)
        self.mfr_cb.grid(row=2, column=1, sticky='w', **PAD)
        if mfr_labels:
            self.mfr_cb.current(0)

        tk.Label(root, text='Model Name:').grid(
            row=3, column=0, sticky='w', **PAD)
        self.model_name_var = tk.StringVar()
        tk.Entry(root, textvariable=self.model_name_var, width=34).grid(
            row=3, column=1, sticky='w', **PAD)

        tk.Label(root, text='Protection Level:').grid(
            row=4, column=0, sticky='w', **PAD)
        self.prot_var = tk.StringVar(value=self.PROTECTION_LEVELS[2])
        ttk.Combobox(root, textvariable=self.prot_var,
                     values=self.PROTECTION_LEVELS,
                     state='readonly', width=14).grid(
            row=4, column=1, sticky='w', **PAD)

        tk.Label(root, text='SKU:').grid(row=5, column=0, sticky='w', **PAD)
        self.sku_var = tk.StringVar()
        tk.Entry(root, textvariable=self.sku_var, width=22).grid(
            row=5, column=1, sticky='w', **PAD)

        tk.Label(root, text='V50 Velocity (m/s):').grid(
            row=6, column=0, sticky='w', **PAD)
        self.v50_var = tk.StringVar(value='480')
        tk.Spinbox(root, from_=300, to=900, increment=5,
                   textvariable=self.v50_var, width=8).grid(
            row=6, column=1, sticky='w', **PAD)

        tk.Label(root, text='Backface Deformation (mm):').grid(
            row=7, column=0, sticky='w', **PAD)
        self.bfd_var = tk.StringVar(value='25')
        tk.Spinbox(root, from_=0, to=100, increment=1,
                   textvariable=self.bfd_var, width=8).grid(
            row=7, column=1, sticky='w', **PAD)

        tk.Label(root, text='Warranty (years):').grid(
            row=8, column=0, sticky='w', **PAD)
        self.warranty_var = tk.StringVar(value='5')
        tk.Spinbox(root, from_=1, to=15, increment=1,
                   textvariable=self.warranty_var, width=8).grid(
            row=8, column=1, sticky='w', **PAD)

        tk.Label(root, text='── Batch ──────────────────',
                 font=('Arial', 9), fg='grey').grid(
            row=9, column=0, columnspan=2, sticky='w', padx=12, pady=(8, 0))

        tk.Label(root, text='Batch Number:').grid(
            row=10, column=0, sticky='w', **PAD)
        self.batch_no_var = tk.StringVar()
        tk.Entry(root, textvariable=self.batch_no_var, width=22).grid(
            row=10, column=1, sticky='w', **PAD)

        tk.Label(root, text='Unit Cost (USD):').grid(
            row=11, column=0, sticky='w', **PAD)
        self.cost_var = tk.StringVar(value='350.00')
        tk.Spinbox(root, from_=50, to=5000, increment=10,
                   textvariable=self.cost_var, width=10,
                   format='%.2f').grid(row=11, column=1, sticky='w', **PAD)

        tk.Label(root, text='Delivery Date:').grid(
            row=12, column=0, sticky='w', **PAD)
        self.del_date = DateEntry(root, width=14, date_pattern='yyyy-mm-dd')
        self.del_date.grid(row=12, column=1, sticky='w', **PAD)

        tk.Label(root, text='Quantity:').grid(
            row=13, column=0, sticky='w', **PAD)
        self.qty_var = tk.StringVar(value='10')
        tk.Spinbox(root, from_=1, to=500, increment=1,
                   textvariable=self.qty_var, width=8).grid(
            row=13, column=1, sticky='w', **PAD)

        tk.Label(root, text='── Unit (applied to each unit in batch) ──',
                 font=('Arial', 9), fg='grey').grid(
            row=14, column=0, columnspan=2, sticky='w', padx=12, pady=(8, 0))

        tk.Label(root, text='Weight (kg):').grid(
            row=15, column=0, sticky='w', **PAD)
        self.weight_var = tk.StringVar(value='1.50')
        ttk.Combobox(root, textvariable=self.weight_var,
                     values=self.WEIGHTS,
                     state='readonly', width=10).grid(
            row=15, column=1, sticky='w', **PAD)

        tk.Label(root, text='Size:').grid(row=16, column=0, sticky='w', **PAD)
        self.size_var = tk.StringVar(value='M')
        ttk.Combobox(root, textvariable=self.size_var,
                     values=self.SIZES,
                     state='readonly', width=8).grid(
            row=16, column=1, sticky='w', **PAD)

        tk.Label(root, text='Production Date:').grid(
            row=17, column=0, sticky='w', **PAD)
        self.prod_date = DateEntry(root, width=14, date_pattern='yyyy-mm-dd')
        self.prod_date.grid(row=17, column=1, sticky='w', **PAD)

        tk.Button(root, text='✔  Register Batch',
                  command=self.submit,
                  bg='#2E5496', fg='white',
                  font=('Arial', 11, 'bold'),
                  width=24, cursor='hand2').grid(
            row=18, column=0, columnspan=2, pady=16)

    def submit(self):
        mfr_sel = self.mfr_var.get()
        if not mfr_sel:
            messagebox.showwarning('Validation', 'Please select a manufacturer.')
            return
        mfr_id = int(mfr_sel.split(' — ')[0])

        model_name = self.model_name_var.get().strip()
        sku        = self.sku_var.get().strip().upper()
        batch_no   = self.batch_no_var.get().strip().upper()

        if not model_name:
            messagebox.showwarning('Validation', 'Model name is required.'); return
        if not sku:
            messagebox.showwarning('Validation', 'SKU is required.'); return
        if not batch_no:
            messagebox.showwarning('Validation', 'Batch number is required.'); return

        try:
            qty = int(self.qty_var.get())
        except ValueError:
            messagebox.showwarning('Validation', 'Quantity must be an integer.'); return

        try:
            if _sku_exists(sku):
                messagebox.showerror('Duplicate SKU',
                    f'SKU "{sku}" already exists. Choose a different SKU.')
                return
        except Exception as e:
            messagebox.showerror('DB Error', str(e)); return

        prot_level  = self.prot_var.get()
        v50         = self.v50_var.get() or None
        bfd         = self.bfd_var.get() or None
        warranty    = self.warranty_var.get() or None
        cost        = self.cost_var.get()
        del_date    = self.del_date.get_date().strftime('%Y-%m-%d')
        weight      = self.weight_var.get()
        size        = self.size_var.get()
        prod_date   = self.prod_date.get_date().strftime('%Y-%m-%d')

        conn = get_connection()
        cur  = conn.cursor()
        try:
            cur.execute(
                """INSERT INTO armormodel
                   (manufacturerID, modelName, protectionLevel,
                    v50Velocity, backfaceDeformation, SKU, warrantyYears)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (mfr_id, model_name, prot_level, v50, bfd, sku, warranty)
            )
            model_id = cur.lastrowid

            cur.execute(
                """INSERT INTO batch
                   (modelID, batchNumber, unitCost, deliveryDate, quantity)
                   VALUES (%s, %s, %s, %s, %s)""",
                (model_id, batch_no, cost, del_date, qty)
            )

            for i in range(qty):
                sn = f"{batch_no}-{i + 1:03d}"
                cur.execute(
                    """INSERT INTO bodyarmor
                       (modelID, serialNumber, productionDate,
                        conditionStatus, weight, size)
                       VALUES (%s, %s, %s, 'New', %s, %s)""",
                    (model_id, sn, prod_date, weight, size)
                )

            conn.commit()
            messagebox.showinfo(
                'Success ✔',
                f'Registered model "{model_name}" (modelID={model_id})\n'
                f'Batch: {batch_no}  |  Units added: {qty}'
            )
            self._clear()

        except Exception as e:
            conn.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            cur.close()
            conn.close()

    def _clear(self):
        self.model_name_var.set('')
        self.sku_var.set('')
        self.batch_no_var.set('')
        self.qty_var.set('10')
        self.prot_var.set(self.PROTECTION_LEVELS[2])
        self.weight_var.set('1.50')
        self.size_var.set('M')
        self.warranty_var.set('5')
        self.cost_var.set('350.00')
        self.v50_var.set('480')
        self.bfd_var.set('25')
