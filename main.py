import tkinter as tk
from tkinter import messagebox

from form_register_batch   import RegisterBatchForm
from form_update_condition import UpdateConditionForm
from form_certify_model    import CertifyModelForm
from form_decommission     import DecommissionForm
from reports import (show_inventory_report,
                     show_compliance_report,
                     show_readiness_report)


class MainMenu:
    def __init__(self, root):
        self.root = root
        root.title('Body Armor DBS')
        root.resizable(False, False)
        self._build()

    def _build(self):
        # ── Header ──
        header = tk.Frame(self.root, bg='#1F3864', padx=20, pady=14)
        header.pack(fill='x')
        tk.Label(header, text='Body Armor DBS',
                 font=('Arial', 18, 'bold'),
                 bg='#1F3864', fg='white').pack()
        tk.Label(header, text='Inventory & Quality Management System',
                 font=('Arial', 10),
                 bg='#1F3864', fg='#AABBD0').pack()

        body = tk.Frame(self.root, padx=24, pady=16)
        body.pack()

        tk.Label(body, text='DATA MANIPULATION FORMS',
                 font=('Arial', 10, 'bold'), fg='#2E5496').grid(
            row=0, column=0, columnspan=2, sticky='w', pady=(0, 6))

        form_buttons = [
            ('Form 1',
             'Register New Batch',
             'Registers a new armor model, production batch,\n'
             'and individual units in one operation.',
             lambda: self._open(RegisterBatchForm),
             '#2E5496'),
            ('Form 2',
             'Update Condition Status',
             'Updates the condition and inspection date\n'
             'of an existing armor unit.',
             lambda: self._open(UpdateConditionForm),
             '#2E5496'),
            ('Form 3',
             'Record Certification',
             'Adds or updates a certification record\n'
             'for an armor model (QC Inspector).',
             lambda: self._open(CertifyModelForm),
             '#2E5496'),
            ('Form 4',
             'Decommission Unit',
             'Permanently removes an expired or\n'
             'irreparably damaged unit from inventory.',
             lambda: self._open(DecommissionForm),
             '#8B0000'),
        ]

        for i, (tag, title, desc, cmd, color) in enumerate(form_buttons):
            row = i + 1
            tk.Label(body, text=tag,
                     font=('Arial', 9, 'bold'),
                     bg=color, fg='white',
                     padx=6, pady=2).grid(
                row=row, column=0, sticky='nw', padx=(0, 10), pady=6)
            frm = tk.Frame(body)
            frm.grid(row=row, column=1, sticky='w', pady=6)
            tk.Label(frm, text=title,
                     font=('Arial', 11, 'bold')).pack(anchor='w')
            tk.Label(frm, text=desc,
                     font=('Arial', 9), fg='#555').pack(anchor='w')
            tk.Button(frm, text=f'Open {tag} \u2192',
                      command=cmd,
                      bg=color, fg='white',
                      cursor='hand2', width=16).pack(anchor='w', pady=(4, 0))

        tk.Frame(body, height=1, bg='#CCCCCC').grid(
            row=6, column=0, columnspan=2, sticky='we', pady=14)

        tk.Label(body, text='REPORTS',
                 font=('Arial', 10, 'bold'), fg='#2E5496').grid(
            row=7, column=0, columnspan=2, sticky='w', pady=(0, 6))

        report_buttons = [
            ('R1', 'Inventory Status Report',
             'All units with expiry dates and unit cost.',
             lambda: show_inventory_report(self.root)),
            ('R2', 'Certification Compliance Report',
             'Per-model certifications with validity status and unit counts.',
             lambda: show_compliance_report(self.root)),
            ('R3', 'Equipment Readiness Report',
             'Condition-status breakdown per model with avg days until expiry.',
             lambda: show_readiness_report(self.root)),
        ]

        for i, (tag, title, desc, cmd) in enumerate(report_buttons):
            row = 8 + i
            tk.Label(body, text=tag,
                     font=('Arial', 9, 'bold'),
                     bg='#2E5496', fg='white',
                     padx=6, pady=2).grid(
                row=row, column=0, sticky='nw', padx=(0, 10), pady=6)
            frm = tk.Frame(body)
            frm.grid(row=row, column=1, sticky='w', pady=6)
            tk.Label(frm, text=title,
                     font=('Arial', 11, 'bold')).pack(anchor='w')
            tk.Label(frm, text=desc,
                     font=('Arial', 9), fg='#555').pack(anchor='w')
            tk.Button(frm, text=f'Generate {tag} \u2192',
                      command=cmd,
                      bg='#2E5496', fg='white',
                      cursor='hand2', width=18).pack(anchor='w', pady=(4, 0))

        tk.Label(self.root,
                 text='Body Armors DB  \u2022  Ukrainian Catholic University  \u2022  2026',
                 font=('Arial', 8), fg='#999').pack(pady=(0, 8))

    def _open(self, form_class):
        win = tk.Toplevel(self.root)
        form_class(win)


if __name__ == '__main__':
    root = tk.Tk()
    MainMenu(root)
    root.mainloop()
