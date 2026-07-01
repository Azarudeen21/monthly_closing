import frappe
from monthly_closing.monthly_closing.checks.utils import check_draft_documents, mark_pending


def run_payroll_check(task, company):
    if task.task_name == "Payroll Posted":
        if frappe.db.exists("DocType", "Salary Slip"):
            check_draft_documents(
                task,
                "Salary Slip",
                company,
                "No draft Salary Slips found.",
                "{count} draft Salary Slip(s) found."
            )
        else:
            mark_pending(task, "HRMS/Salary Slip not installed. Manual verification required.")
