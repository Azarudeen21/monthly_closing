import frappe
from frappe.model.document import Document


class MonthlyClosingPeriod(Document):
    def validate(self):
        if not self.closing_period_name and self.company and self.month and self.year:
            self.closing_period_name = f"{self.company} - {self.month} {self.year}"
