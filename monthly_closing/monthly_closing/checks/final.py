import frappe
from monthly_closing.monthly_closing.checks.utils import mark_completed, mark_pending


def run_final_check(task, company):
    if task.task_name == "Financial Reports Reviewed":
        mark_pending(task, "Manual review required for Financial Reports.")

    elif task.task_name == "Accounting Period Locked":
        if frappe.db.exists("DocType", "Accounting Period"):
            count = frappe.db.count("Accounting Period", {
                "company": company,
                "docstatus": 1
            })
            if count > 0:
                mark_completed(task, "Submitted Accounting Period found.")
            else:
                mark_pending(task, "No submitted Accounting Period found.")
        else:
            mark_pending(task, "Accounting Period DocType not found.")
