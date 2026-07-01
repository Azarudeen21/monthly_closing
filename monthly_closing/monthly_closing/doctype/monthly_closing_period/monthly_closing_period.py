import frappe
from frappe.model.document import Document


class MonthlyClosingPeriod(Document):
    def validate(self):
        self.set_closing_period_name()
        self.calculate_closing_percentage()

    def set_closing_period_name(self):
        if self.company and self.month and self.year:
            self.closing_period_name = f"{self.company} - {self.month} {self.year}"

    def calculate_closing_percentage(self):
        if not self.tasks:
            self.closing_percentage = 0
            return

        completed = len([task for task in self.tasks if task.status == "Completed"])
        self.closing_percentage = (completed / len(self.tasks)) * 100


@frappe.whitelist()
def get_template_tasks(template):
    if not template:
        return []

    template_doc = frappe.get_doc("Monthly Closing Template", template)

    tasks = []
    for task in template_doc.tasks:
        tasks.append({
            "task_name": task.task_name,
            "category": task.category,
            "responsible_user": task.default_responsible_user,
            "due_days": task.due_days
        })

    return tasks