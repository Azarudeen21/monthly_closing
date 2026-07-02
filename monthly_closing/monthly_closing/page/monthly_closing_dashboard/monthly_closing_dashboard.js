frappe.pages["monthly-closing-dashboard"].on_page_load = function(wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: "Monthly Closing Dashboard",
        single_column: true
    });

    $(page.body).html(`
        <div class="monthly-closing-dashboard">
            <div class="row">
                <div class="col-md-3"><div class="dashboard-card" id="total-periods"></div></div>
                <div class="col-md-3"><div class="dashboard-card" id="pending-approval"></div></div>
                <div class="col-md-3"><div class="dashboard-card" id="pending-tasks"></div></div>
                <div class="col-md-3"><div class="dashboard-card" id="completion"></div></div>
            </div>

            <div class="mt-4">
                <h4>Recent Closing Periods</h4>
                <div id="recent-periods"></div>
            </div>
        </div>
    `);

    page.add_inner_button("Refresh", () => {
        load_dashboard();
    });

    page.add_inner_button("New Closing Period", () => {
        frappe.new_doc("Monthly Closing Period");
    });

    function card(title, value, subtitle) {
        return `
            <div style="padding: 18px; border: 1px solid #e5e5e5; border-radius: 10px; background: white;">
                <div style="font-size: 13px; color: #6c757d;">${title}</div>
                <div style="font-size: 28px; font-weight: 600; margin-top: 8px;">${value}</div>
                <div style="font-size: 12px; color: #8d99a6; margin-top: 4px;">${subtitle || ""}</div>
            </div>
        `;
    }

    function load_dashboard() {
        frappe.call({
            method: "monthly_closing.monthly_closing.page.monthly_closing_dashboard.monthly_closing_dashboard.get_dashboard_data",
            callback(r) {
                const data = r.message;

                $("#total-periods").html(card("Total Periods", data.total_periods, "All closing periods"));
                $("#pending-approval").html(card("Pending Approval", data.pending_approval, "Waiting for approval"));
                $("#pending-tasks").html(card("Pending Tasks", data.pending_tasks, "Open closing tasks"));
                $("#completion").html(card("Completion", `${data.completion_percentage.toFixed(1)}%`, "Overall task completion"));

                let rows = "";

                data.recent_periods.forEach(period => {
                    rows += `
                        <tr>
                            <td><a href="/app/monthly-closing-period/${period.name}">${period.name}</a></td>
                            <td>${period.company || ""}</td>
                            <td>${period.month || ""} ${period.year || ""}</td>
                            <td>${period.status || ""}</td>
                            <td>${period.approval_status || ""}</td>
                            <td>${period.closing_percentage || 0}%</td>
                        </tr>
                    `;
                });

                $("#recent-periods").html(`
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Period</th>
                                <th>Company</th>
                                <th>Month</th>
                                <th>Status</th>
                                <th>Approval</th>
                                <th>Closing %</th>
                            </tr>
                        </thead>
                        <tbody>${rows}</tbody>
                    </table>
                `);
            }
        });
    }

    load_dashboard();
};
