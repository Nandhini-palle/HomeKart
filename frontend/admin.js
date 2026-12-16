
// ==========================================
// HOMEKART ADMIN DASHBOARD
// ==========================================

(function () {

    "use strict";

    const base = "/api/admin";

    function escapeHTML(value) {
        return String(value ?? "").replace(
            /[&<>"']/g,
            character => ({
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;"
            })[character]
        );
    }

    function currency(value) {
        return Number(value || 0).toLocaleString(
            "en-IN",
            {
                style: "currency",
                currency: "INR"
            }
        );
    }

    async function adminAPI(path, method = "GET", body) {

        const options = {
            method: method,
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json"
            }
        };

        if (body !== undefined) {
            options.body = JSON.stringify(body);
        }

        const response = await fetch(
            base + path,
            options
        );

        const contentType =
            response.headers.get("Content-Type") || "";

        if (!contentType.includes("application/json")) {
            throw new Error(
                "Server returned HTTP " + response.status
            );
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Request failed"
            );
        }

        return result;
    }

    function container() {
        return document.getElementById("adminContent");
    }

    function showError(error) {
        const target = container();

        if (target) {
            target.textContent = error.message;
        } else {
            alert(error.message);
        }
    }

    // ==========================================
    // MAIN ADMIN DASHBOARD
    // ==========================================

    window.openAdminDashboard = async function () {

        const main = document.getElementById("main");

        if (!main) {
            alert("Main application container not found");
            return;
        }

        try {

            const profile = await adminAPI("/profile");

            main.innerHTML = `
                <section class="hk-admin">

                    <div class="admin-header">
                        <h1>HomeKart Admin Dashboard</h1>
                        <p>Welcome, ${escapeHTML(profile.full_name)}</p>
                    </div>

                    <div class="admin-navigation">
                        <button onclick="adminLogout()">
                            🚪  Logout / Switch Account
                        </button>

                        <button data-page="dashboard">
                            Overview
                        </button>

                        <button data-page="customers">
                            Customers
                        </button>

                        <button data-page="sellers">
                            Sellers
                        </button>

                        <button data-page="products">
                            Products
                        </button>

                        <button data-page="orders">
                            Orders
                        </button>

                        <button data-page="payments">
                            Payments
                        </button>

                        <button data-page="demo-payments">
                            Demo Payments
                        </button>

                        <button data-page="categories">
                            Categories
                        </button>

                    </div>

                    <div id="adminContent">
                        Loading dashboard...
                    </div>

                </section>
            `;

            main.querySelectorAll("[data-page]")
                .forEach(button => {

                    button.addEventListener("click", () => {
                        loadPage(button.dataset.page);
                    });

                });

            await loadPage("dashboard");

        } catch (error) {
            showError(error);
        }
    };

    // ==========================================
    // DASHBOARD STATISTICS
    // ==========================================

    async function dashboard() {

        const data = await adminAPI("/dashboard");

        const metrics = [
            ["Total Customers", data.total_customers],
            ["Total Sellers", data.total_sellers],
            ["Total Businesses", data.total_businesses],
            ["Active Businesses", data.active_businesses],
            ["Total Products", data.total_products],
            ["Total Orders", data.total_orders],
            ["Pending Payments", data.pending_payments],
            ["Paid Revenue", currency(data.paid_revenue)],
            ["Pending COD", currency(data.pending_cod_value)]
        ];

        container().innerHTML = `
            <h2>Marketplace Overview</h2>

            <div class="admin-stat-grid">

                ${metrics.map(([label, value]) => `
                    <div class="admin-stat-card">
                        <p>${escapeHTML(label)}</p>
                        <h2>${escapeHTML(value)}</h2>
                    </div>
                `).join("")}

            </div>
        `;
    }

    // ==========================================
    // GENERIC TABLE
    // ==========================================

    function renderTable(title, rows, columns, actions) {

        container().innerHTML = `
            <h2>${escapeHTML(title)}</h2>

            <p>Total records: ${rows.length}</p>

            <div class="admin-table-wrapper">

                <table class="admin-table">

                    <thead>
                        <tr>

                            ${columns.map(column => `
                                <th>
                                    ${escapeHTML(column[1])}
                                </th>
                            `).join("")}

                            ${actions ? "<th>Actions</th>" : ""}

                        </tr>
                    </thead>

                    <tbody>

                        ${rows.map(row => `
                            <tr>

                                ${columns.map(column => `
                                    <td>
                                        ${escapeHTML(row[column[0]])}
                                    </td>
                                `).join("")}

                                ${actions
                                    ? `<td>${actions(row)}</td>`
                                    : ""}

                            </tr>
                        `).join("")}

                    </tbody>

                </table>

                ${rows.length === 0
                    ? "<p>No records found.</p>"
                    : ""}

            </div>
        `;
    }

    // ==========================================
    // CUSTOMER MANAGEMENT
    // ==========================================

    async function customers() {

        const rows = await adminAPI("/customers");

        renderTable("Customer Management", rows, [
            ["user_id", "Customer ID"],
            ["full_name", "Name"],
            ["email", "Email"],
            ["phone", "Mobile"],
            ["created_at", "Registered Date"]
        ]);
    }

    // ==========================================
    // SELLER MANAGEMENT
    // ==========================================

    async function sellers() {

        const rows = await adminAPI("/sellers");

        renderTable("Seller Management", rows, [
            ["business_id", "Business ID"],
            ["brand_name", "Brand"],
            ["full_name", "Seller"],
            ["email", "Email"],
            ["phone", "Mobile"],
            ["is_active", "Active"]
        ], row => `
            <button onclick="adminToggleSeller(
                ${Number(row.business_id)},
                ${Number(row.is_active) ? 0 : 1}
            )">
                ${Number(row.is_active)
                    ? "Deactivate"
                    : "Activate"}
            </button>
        `);
    }

    window.adminToggleSeller = async function (id, active) {

        if (!confirm("Change business availability?")) {
            return;
        }

        try {

            await adminAPI(
                "/sellers/" + id,
                "PATCH",
                { is_active: active }
            );

            await sellers();

        } catch (error) {
            alert(error.message);
        }
    };

    // ==========================================
    // PRODUCT MANAGEMENT
    // ==========================================

    async function products() {

        const rows = await adminAPI("/products");

        renderTable("Product Management", rows, [
            ["product_id", "Product ID"],
            ["product_name", "Product"],
            ["brand_name", "Brand"],
            ["category_name", "Category"],
            ["price", "Price (INR)"],
            ["stock_quantity", "Stock"],
            ["is_available", "Available"]
        ], row => `
            <button onclick="adminToggleProduct(
                ${Number(row.product_id)},
                ${Number(row.is_available) ? 0 : 1}
            )">
                ${Number(row.is_available)
                    ? "Disable"
                    : "Enable"}
            </button>
        `);
    }

    window.adminToggleProduct = async function (id, available) {

        if (!confirm("Change product availability?")) {
            return;
        }

        try {

            await adminAPI(
                "/products/" + id,
                "PATCH",
                { is_available: available }
            );

            await products();

        } catch (error) {
            alert(error.message);
        }
    };

    // ==========================================
    // ORDER MANAGEMENT
    // ==========================================

    async function orders() {

        const rows = await adminAPI("/orders");

        const result = await adminAPI("/order-statuses");

        const statuses = result.statuses || [];

        const lifecycle = [
            "Pending",
            "Confirmed",
            "Preparing",
            "Processing",
            "Packed",
            "Shipped",
            "Out for Delivery",
            "Delivered"
        ].filter(status => statuses.includes(status));

        renderTable("Order Management", rows, [
            ["order_id", "Order ID"],
            ["full_name", "Customer"],
            ["total_amount", "Amount (INR)"],
            ["order_status", "Order Status"],
            ["payment_method", "Payment Method"],
            ["payment_status", "Payment Status"]
        ], row => {

            const id = Number(row.order_id);

            const index = lifecycle.indexOf(
                row.order_status
            );

            const nextStatus = index >= 0
                ? lifecycle[index + 1]
                : null;

            if (!nextStatus) {
                return "No further action";
            }

            return `
                <select id="adminOrderStatus${id}">
                    <option value="${escapeHTML(nextStatus)}">
                        ${escapeHTML(nextStatus)}
                    </option>
                </select>

                <button onclick="adminUpdateOrder(${id})">
                    Update
                </button>
            `;
        });
    }

    window.adminUpdateOrder = async function (id) {

        const field = document.getElementById(
            "adminOrderStatus" + id
        );

        if (!field) return;

        const status = field.value;

        if (!confirm("Update order to " + status + "?")) {
            return;
        }

        try {

            await adminAPI(
                "/orders/" + id + "/status",
                "PATCH",
                { order_status: status }
            );

            alert("Order status updated");

            await orders();

        } catch (error) {
            alert(error.message);
        }
    };

    // ==========================================
    // PAYMENT MANAGEMENT
    // ==========================================

    async function payments() {

        const rows = await adminAPI("/payments");

        renderTable("Payment Management", rows, [
            ["order_id", "Order ID"],
            ["full_name", "Customer"],
            ["total_amount", "Amount (INR)"],
            ["payment_method", "Method"],
            ["payment_status", "Payment Status"],
            ["order_status", "Delivery Status"]
        ], row => {

            if (
                row.payment_method === "Cash on Delivery" &&
                row.payment_status === "Pending" &&
                row.order_status === "Delivered"
            ) {
                return `
                    <button onclick="adminConfirmPayment(
                        ${Number(row.order_id)}
                    )">
                        Confirm COD
                    </button>
                `;
            }

            if (row.payment_status === "Paid") {
                return "Payment received";
            }

            return "Not eligible";
        });
    }

    window.adminConfirmPayment = async function (id) {

        if (!confirm(
            "Confirm only if the COD payment was received. Continue?"
        )) {
            return;
        }

        try {

            await adminAPI(
                "/orders/" + id + "/payment",
                "PATCH",
                { confirm_received: true }
            );

            alert("COD payment confirmed");

            await payments();

        } catch (error) {
            alert(error.message);
        }
    };

    // ==========================================
    // DEMO PAYMENT HISTORY
    // ==========================================

    async function demoPayments() {

        const rows = await adminAPI("/demo-payments");

        renderTable("Demo Payments - No Real Money", rows, [
            ["demo_payment_id", "ID"],
            ["user_id", "User ID"],
            ["reference", "Reference"],
            ["payment_method", "Method"],
            ["amount", "Demo Amount"],
            ["outcome", "Result"],
            ["created_at", "Date"]
        ]);
    }

    // ==========================================
    // CATEGORY MANAGEMENT
    // ==========================================

    async function categories() {

        const rows = await adminAPI("/categories");

        renderTable("Categories and Subcategories", rows, [
            ["category_id", "Category ID"],
            ["category_name", "Category"],
            ["subcategory_id", "Subcategory ID"],
            ["subcategory_name", "Subcategory"]
        ]);
    }

    // ==========================================
    // PAGE NAVIGATION
    // ==========================================

    async function loadPage(page) {

        const pages = {
            dashboard: dashboard,
            customers: customers,
            sellers: sellers,
            products: products,
            orders: orders,
            payments: payments,
            "demo-payments": demoPayments,
            categories: categories
        };

        try {

            container().textContent = "Loading...";

            await pages[page]();

        } catch (error) {
            showError(error);
        }
    }

})();

// ==========================================
// END HOMEKART ADMIN JAVASCRIPT
// ==========================================

// ==========================================
// ADMIN LOGOUT AND ACCOUNT SWITCHING
// ==========================================

window.adminLogout = async function () {

    if (!confirm("Do you want to logout and switch accounts?")) {
        return;
    }

    try {

        const response = await fetch('/api/logout', {

            method: 'POST',

            credentials: 'same-origin',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify({})

        });

        if (!response.ok) {
            throw new Error(
                "Logout failed: HTTP " + response.status
            );
        }

        alert("Logged out successfully");

        await window.account();

    } catch (error) {

        alert(error.message);

    }

};

// ==========================================
// END ADMIN LOGOUT
// ==========================================