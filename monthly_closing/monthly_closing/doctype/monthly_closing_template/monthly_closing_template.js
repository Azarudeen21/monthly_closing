frappe.ui.form.on("Monthly Closing Template", {
    refresh(frm) {
        frm.add_custom_button("Generate Standard Template", () => {
            const tasks = [
                ["Sales Invoices Posted", "Finance"],
                ["Purchase Invoices Posted", "Finance"],
                ["Credit Notes Posted", "Finance"],
                ["Debit Notes Posted", "Finance"],
                ["Journal Entries Completed", "Finance"],
                ["Bank Reconciliation Completed", "Finance"],
                ["Accrual Entries Posted", "Finance"],
                ["Deferred Revenue Processed", "Finance"],
                ["Deferred Expense Processed", "Finance"],
                ["Exchange Rate Revaluation Done", "Finance"],
                ["Depreciation Posted", "Finance"],
                ["Stock Reconciliation Completed", "Inventory"],
                ["Negative Stock Checked", "Inventory"],
                ["Pending Delivery Notes Checked", "Sales"],
                ["Pending Purchase Receipts Checked", "Purchase"],
                ["Payroll Posted", "Payroll"],
                ["VAT Return Verified", "Tax"],
                ["ZATCA Submission Verified", "Tax"],
                ["Financial Reports Reviewed", "Final"],
                ["Accounting Period Locked", "Final"]
            ];

            frm.clear_table("tasks");

            tasks.forEach(([task_name, category]) => {
                let row = frm.add_child("tasks");
                row.task_name = task_name;
                row.category = category;
                row.due_days = 3;
            });

            frm.refresh_field("tasks");
            frappe.msgprint("Standard template tasks generated.");
        });
    }
});