import frappe


def mark_completed(task, message):
    task.status = "Completed"
    task.remarks = message
    task.checked_by = frappe.session.user
    task.checked_on = frappe.utils.now()


def mark_pending(task, message):
    task.status = "Pending"
    task.remarks = message
    task.checked_by = frappe.session.user
    task.checked_on = frappe.utils.now()


def check_draft_documents(task, doctype, company, success_message, pending_message):
    count = frappe.db.count(doctype, {"docstatus": 0, "company": company})

    if count == 0:
        mark_completed(task, success_message)
    else:
        mark_pending(task, pending_message.format(count=count))


def check_submitted_documents(task, doctype, company, success_message, pending_message):
    count = frappe.db.count(doctype, {"docstatus": 1, "company": company})

    if count > 0:
        mark_completed(task, success_message)
    else:
        mark_pending(task, pending_message)
