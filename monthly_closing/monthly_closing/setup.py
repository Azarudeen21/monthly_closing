import json
import frappe


def setup_workspace():
    workspace_name = "Monthly Closing"

    if frappe.db.exists("Workspace", workspace_name):
        doc = frappe.get_doc("Workspace", workspace_name)
    else:
        doc = frappe.new_doc("Workspace")
        doc.name = workspace_name

    doc.title = "Monthly Closing"
    doc.label = "Monthly Closing"
    doc.module = "Monthly Closing"
    doc.public = 1
    doc.is_hidden = 0
    doc.icon = "calendar"
    doc.type = "Workspace"

    doc.content = json.dumps([
        {"type": "header", "data": {"text": "Monthly Closing"}},
        {"type": "paragraph", "data": {"text": "Manage monthly closing periods, templates, approvals, reports, and dashboard."}}
    ])

    doc.set("shortcuts", [])

    shortcuts = [
        ("Monthly Closing Dashboard", "Page", "monthly-closing-dashboard"),
        ("Monthly Closing Period", "DocType", "Monthly Closing Period"),
        ("Monthly Closing Template", "DocType", "Monthly Closing Template"),
        ("Monthly Closing Settings", "DocType", "Monthly Closing Settings"),
        ("Monthly Closing Summary", "Report", "Monthly Closing Summary"),
        ("Pending Closing Tasks", "Report", "Pending Closing Tasks"),
        ("My Closing Tasks", "Report", "My Closing Tasks"),
        ("Monthly Closing Audit Report", "Report", "Monthly Closing Audit Report"),
    ]

    for label, link_type, link_to in shortcuts:
        doc.append("shortcuts", {
            "label": label,
            "type": link_type,
            "link_to": link_to
        })

    doc.save(ignore_permissions=True)
    frappe.db.commit()
    print("Monthly Closing workspace updated")
