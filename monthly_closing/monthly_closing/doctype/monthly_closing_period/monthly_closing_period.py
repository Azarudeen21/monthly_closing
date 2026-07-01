import frappe
from frappe.model.document import Document


DEFAULT_CLOSING_TASKS = [
    ("Sales Invoices Posted", "Finance"),
    ("Purchase Invoices Posted", "Finance"),
    ("Credit Notes Posted", "Finance"),
    ("Debit Notes Posted", "Finance"),
    ("Journal Entries Completed", "Finance"),
    ("Bank Reconciliation Completed", "Finance"),
    ("Accrual Entries Posted", "Finance"),
    ("Deferred Revenue Processed", "Finance"),
    ("Deferred Expense Processed", "Finance"),
    ("Exchange Rate Revaluation Done", "Finance"),
    ("Depreciation Posted", "Finance"),
    ("Stock Reconciliation Completed", "Inventory"),
    ("Negative Stock Checked", "Inventory"),
    ("Pending Delivery Notes Checked", "Sales"),
    ("Pending Purchase Receipts Checked", "Purchase"),
    ("Payroll Posted", "Payroll"),
    ("VAT Return Verified", "Tax"),
    ("ZATCA Submission Verified", "Tax"),
    ("Financial Reports Reviewed", "Final"),
    ("Accounting Period Locked", "Final"),
]


class MonthlyClosingPeriod(Document):
    def validate(self):
        self.set_closing_period_name()
        self.create_default_tasks()
        self.calculate_closing_percentage()

    def set_closing_period_name(self):
        if self.company and self.month and self.year:
            self.closing_period_name = f"{self.company} - {self.month} {self.year}"

    def create_default_tasks(self):
        if self.tasks:
            return

        for task_name, category in DEFAULT_CLOSING_TASKS:
            self.append("tasks", {
                "task_name": task_name,
                "category": category,
                "status": "Pending"
            })

    def calculate_closing_percentage(self):
        if not self.tasks:
            self.closing_percentage = 0
            return

        completed = len([task for task in self.tasks if task.status == "Completed"])
        self.closing_percentage = (completed / len(self.tasks)) * 100
