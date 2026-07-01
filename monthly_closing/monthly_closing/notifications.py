import frappe


def send_closing_notification(subject, message, recipients):
    if not recipients:
        return

    frappe.sendmail(
        recipients=recipients,
        subject=subject,
        message=message,
        delayed=False
    )


def notify_approver(doc):
    approver = frappe.db.get_single_value("Monthly Closing Settings", "default_approver")

    if not approver:
        return

    subject = f"Monthly Closing Approval Required: {doc.name}"

    message = f"""
    <p>Dear User,</p>
    <p>A Monthly Closing Period is pending your approval.</p>
    <p><b>Period:</b> {doc.name}</p>
    <p><b>Company:</b> {doc.company}</p>
    <p><b>Month:</b> {doc.month} {doc.year}</p>
    <p>Please review and approve it in ERPNext.</p>
    """

    send_closing_notification(subject, message, [approver])


def notify_task_users(doc):
    recipients = list(set([
        task.responsible_user
        for task in doc.tasks
        if task.responsible_user
    ]))

    if not recipients:
        return

    subject = f"Monthly Closing Tasks Assigned: {doc.name}"

    message = f"""
    <p>Dear User,</p>
    <p>Monthly Closing tasks have been assigned.</p>
    <p><b>Period:</b> {doc.name}</p>
    <p><b>Company:</b> {doc.company}</p>
    <p>Please check your pending closing tasks in ERPNext.</p>
    """

    send_closing_notification(subject, message, recipients)
