import frappe
from monthly_closing.monthly_closing.checks.utils import (
    check_draft_documents,
    mark_completed,
    mark_pending,
)


def run_finance_check(task, company):
    if task.task_name == "Sales Invoices Posted":
        check_draft_documents(
            task,
            "Sales Invoice",
            company,
            "No draft Sales Invoices found.",
            "{count} draft Sales Invoice(s) found."
        )

    elif task.task_name == "Purchase Invoices Posted":
        check_draft_documents(
            task,
            "Purchase Invoice",
            company,
            "No draft Purchase Invoices found.",
            "{count} draft Purchase Invoice(s) found."
        )

    elif task.task_name == "Credit Notes Posted":
        count = frappe.db.count("Sales Invoice", {
            "docstatus": 0,
            "company": company,
            "is_return": 1
        })
        if count == 0:
            mark_completed(task, "No draft Credit Notes found.")
        else:
            mark_pending(task, f"{count} draft Credit Note(s) found.")

    elif task.task_name == "Debit Notes Posted":
        count = frappe.db.count("Purchase Invoice", {
            "docstatus": 0,
            "company": company,
            "is_return": 1
        })
        if count == 0:
            mark_completed(task, "No draft Debit Notes found.")
        else:
            mark_pending(task, f"{count} draft Debit Note(s) found.")

    elif task.task_name == "Journal Entries Completed":
        check_draft_documents(
            task,
            "Journal Entry",
            company,
            "No draft Journal Entries found.",
            "{count} draft Journal Entry(s) found."
        )

    elif task.task_name == "Bank Reconciliation Completed":
        mark_pending(task, "Manual verification required for Bank Reconciliation.")

    elif task.task_name == "Accrual Entries Posted":
        mark_pending(task, "Manual verification required for Accrual Entries.")

    elif task.task_name == "Deferred Revenue Processed":
        mark_pending(task, "Manual verification required for Deferred Revenue.")

    elif task.task_name == "Deferred Expense Processed":
        mark_pending(task, "Manual verification required for Deferred Expense.")

    elif task.task_name == "Exchange Rate Revaluation Done":
        mark_pending(task, "Manual verification required for Exchange Rate Revaluation.")

    elif task.task_name == "Depreciation Posted":
        mark_pending(task, "Manual verification required for Depreciation.")
