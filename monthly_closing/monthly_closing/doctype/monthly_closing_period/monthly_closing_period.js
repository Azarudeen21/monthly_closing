frappe.ui.form.on("Monthly Closing Period", {
    refresh(frm) {
        if (frm.is_new()) {
            return;
        }

        frm.add_custom_button("Run Closing Check", () => {
            frappe.call({
                method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.run_closing_checks",
                args: {
                    period: frm.doc.name
                },
                freeze: true,
                freeze_message: "Running closing checks...",
                callback(r) {
                    if (r.message) {
                        frappe.msgprint(r.message.message);
                        frm.reload_doc();
                    }
                }
            });
        });

        if (frm.doc.approval_status !== "Pending Approval" && frm.doc.approval_status !== "Approved") {
            frm.add_custom_button("Submit for Approval", () => {
                frappe.call({
                    method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.submit_for_approval",
                    args: {
                        period: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: "Submitting for approval...",
                    callback(r) {
                        if (r.message) {
                            frappe.msgprint(r.message.message);
                            frm.reload_doc();
                        }
                    }
                });
            });
        }

        if (frm.doc.approval_status === "Pending Approval") {
            frm.add_custom_button("Approve", () => {
                frappe.call({
                    method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.approve_closing",
                    args: {
                        period: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: "Approving...",
                    callback(r) {
                        if (r.message) {
                            frappe.msgprint(r.message.message);
                            frm.reload_doc();
                        }
                    }
                });
            });

            frm.add_custom_button("Reject", () => {
                frappe.prompt(
                    [
                        {
                            fieldname: "remarks",
                            fieldtype: "Small Text",
                            label: "Rejection Remarks",
                            reqd: 1
                        }
                    ],
                    (values) => {
                        frappe.call({
                            method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.reject_closing",
                            args: {
                                period: frm.doc.name,
                                remarks: values.remarks
                            },
                            freeze: true,
                            freeze_message: "Rejecting...",
                            callback(r) {
                                if (r.message) {
                                    frappe.msgprint(r.message.message);
                                    frm.reload_doc();
                                }
                            }
                        });
                    },
                    "Reject Monthly Closing",
                    "Reject"
                );
            });
        }
    },

    closing_template(frm) {
        if (!frm.doc.closing_template) {
            return;
        }

        frappe.call({
            method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.get_template_tasks",
            args: {
                template: frm.doc.closing_template
            },
            callback(r) {
                if (!r.message) {
                    return;
                }

                frm.clear_table("tasks");

                r.message.forEach(task => {
                    let row = frm.add_child("tasks");
                    row.task_name = task.task_name;
                    row.category = task.category;
                    row.responsible_user = task.responsible_user;
                    row.status = "Pending";
                });

                frm.refresh_field("tasks");
                frappe.msgprint("Tasks loaded from template.");
            }
        });
    }
});
