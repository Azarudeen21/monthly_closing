import frappe
from frappe.model.document import Document


class MonthlyClosingPeriod(Document):
    def validate(self):
        self.set_closing_period_name()
        self.calculate_closing_percentage()

    def set_closing_period_name(self):
        if self.company and self.month and self.year:
            self.closing_period_name = f"{self.company} - {self.month} {self.year}"


    def before_submit(self):
        pending_tasks = [
            task.task_name for task in self.tasks
            if task.status not in ["Completed", "Not Applicable"]
        ]

        if pending_tasks:
            frappe.throw(
                "Cannot submit Monthly Closing Period. Pending tasks: "
                + ", ".join(pending_tasks)
            )

        self.status = "Approved"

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

    return [
        {
            "task_name": task.task_name,
            "category": task.category,
            "responsible_user": task.default_responsible_user,
            "due_days": task.due_days
        }
        for task in template_doc.tasks
    ]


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


@frappe.whitelist()
def run_closing_checks(period):
    doc = frappe.get_doc("Monthly Closing Period", period)

    for task in doc.tasks:
        if task.task_name == "Sales Invoices Posted":
            check_draft_documents(
                task,
                "Sales Invoice",
                doc.company,
                "No draft Sales Invoices found.",
                "{count} draft Sales Invoice(s) found."
            )

        elif task.task_name == "Purchase Invoices Posted":
            check_draft_documents(
                task,
                "Purchase Invoice",
                doc.company,
                "No draft Purchase Invoices found.",
                "{count} draft Purchase Invoice(s) found."
            )

        elif task.task_name == "Credit Notes Posted":
            count = frappe.db.count(
                "Sales Invoice",
                {
                    "docstatus": 0,
                    "company": doc.company,
                    "is_return": 1
                }
            )
            if count == 0:
                mark_completed(task, "No draft Credit Notes found.")
            else:
                mark_pending(task, f"{count} draft Credit Note(s) found.")

        elif task.task_name == "Debit Notes Posted":
            count = frappe.db.count(
                "Purchase Invoice",
                {
                    "docstatus": 0,
                    "company": doc.company,
                    "is_return": 1
                }
            )
            if count == 0:
                mark_completed(task, "No draft Debit Notes found.")
            else:
                mark_pending(task, f"{count} draft Debit Note(s) found.")

        elif task.task_name == "Journal Entries Completed":
            check_draft_documents(
                task,
                "Journal Entry",
                doc.company,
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

        elif task.task_name == "Stock Reconciliation Completed":
            check_submitted_documents(
                task,
                "Stock Reconciliation",
                doc.company,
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
            count = frappe.db.count(
                "Delivery Note",
                {
                    "docstatus": 0,
                    "company": doc.company
                }
            )
            if count == 0:
                mark_completed(task, "No draft Delivery Notes found.")
            else:
                mark_pending(task, f"{count} draft Delivery Note(s) found.")

        elif task.task_name == "Pending Purchase Receipts Checked":
            count = frappe.db.count(
                "Purchase Receipt",
                {
                    "docstatus": 0,
                    "company": doc.company
                }
            )
            if count == 0:
                mark_completed(task, "No draft Purchase Receipts found.")
            else:
                mark_pending(task, f"{count} draft Purchase Receipt(s) found.")

        elif task.task_name == "Payroll Posted":
            if frappe.db.exists("DocType", "Salary Slip"):
                check_draft_documents(
                    task,
                    "Salary Slip",
                    doc.company,
                    "No draft Salary Slips found.",
                    "{count} draft Salary Slip(s) found."
                )
            else:
                mark_pending(task, "HRMS/Salary Slip not installed. Manual verification required.")

        elif task.task_name == "VAT Return Verified":
            mark_pending(task, "Manual verification required for VAT Return.")

        elif task.task_name == "ZATCA Submission Verified":
            mark_pending(task, "Manual verification required for ZATCA Submission.")

        elif task.task_name == "Financial Reports Reviewed":
            mark_pending(task, "Manual review required for Financial Reports.")

        elif task.task_name == "Accounting Period Locked":
            if frappe.db.exists("DocType", "Accounting Period"):
                count = frappe.db.count(
                    "Accounting Period",
                    {
                        "company": doc.company,
                        "docstatus": 1
                    }
                )
                if count > 0:
                    mark_completed(task, "Submitted Accounting Period found.")
                else:
                    mark_pending(task, "No submitted Accounting Period found.")
            else:
                mark_pending(task, "Accounting Period DocType not found.")

    doc.calculate_closing_percentage()
    doc.save(ignore_permissions=True)

    return {
        "message": "Closing checks completed",
        "closing_percentage": doc.closing_percentage
    }