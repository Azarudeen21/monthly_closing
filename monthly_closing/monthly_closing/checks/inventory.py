import frappe
from monthly_closing.monthly_closing.checks.utils import (
    check_submitted_documents,
    mark_completed,
    mark_pending,
)


def run_inventory_check(task, company):
    if task.task_name == "Stock Reconciliation Completed":
        check_submitted_documents(
            task,
            "Stock Reconciliation",
            company,
            "At least one submitted Stock Reconciliation found.",
            "No submitted Stock Reconciliation found."
        )

    elif task.task_name == "Negative Stock Checked":
        negative_bins = frappe.db.sql(
            """
            SELECT COUNT(*)
            FROM `tabBin`
            WHERE actual_qty < 0
            """
        )[0][0]

        if negative_bins == 0:
            mark_completed(task, "No negative stock found.")
        else:
            mark_pending(task, f"{negative_bins} item/location negative stock found.")

    elif task.task_name == "Pending Delivery Notes Checked":
        count = frappe.db.count("Delivery Note", {
            "docstatus": 0,
            "company": company
        })
        if count == 0:
            mark_completed(task, "No draft Delivery Notes found.")
        else:
            mark_pending(task, f"{count} draft Delivery Note(s) found.")

    elif task.task_name == "Pending Purchase Receipts Checked":
        count = frappe.db.count("Purchase Receipt", {
            "docstatus": 0,
            "company": company
        })
        if count == 0:
            mark_completed(task, "No draft Purchase Receipts found.")
        else:
            mark_pending(task, f"{count} draft Purchase Receipt(s) found.")
