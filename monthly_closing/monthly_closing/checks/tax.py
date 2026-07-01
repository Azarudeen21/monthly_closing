from monthly_closing.monthly_closing.checks.utils import mark_pending


def run_tax_check(task, company):
    if task.task_name == "VAT Return Verified":
        mark_pending(task, "Manual verification required for VAT Return.")

    elif task.task_name == "ZATCA Submission Verified":
        mark_pending(task, "Manual verification required for ZATCA Submission.")
