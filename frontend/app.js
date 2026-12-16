// ==========================================
// HOMEKART - COMPLETE FRONTEND APPLICATION
// ==========================================

let lang = 'en';
let products = [];
let cats = [];

let customerLocation = null;
let nearbyProducts = null;

const main = document.querySelector('#main');

const categoryIcons = {
    'Food': '🍲',
    'Art and Craft': '🎨',
    'Beauty': '💄',
    'Real Flowers': '💐',
    'Jewellery': '💍',
    'Clothing': '👗',
    'Groceries': '🛒'
};


// ==========================================
// HTML SECURITY
// ==========================================

const esc = x => String(x ?? '').replace(
    /[&<>"']/g,
    c => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    }[c])
);


// ==========================================
// BACKEND API CONNECTION
// ==========================================

async function api(p, m = 'GET', d) {

    const response = await fetch('/api/' + p, {

        method: m,

        headers: {
            'Content-Type': 'application/json'
        },

        ...(m === 'GET'
            ? {}
            : { body: JSON.stringify(d || {}) })

    });

    const result = await response.json();

    if (!response.ok) {

        throw new Error(
            result.error || 'Request failed'
        );

    }

    return result;
}


// ==========================================
// ERROR HANDLING
// ==========================================

async function run(f) {

    try {

        await f();

    } catch (e) {

        console.error(e);

        alert(e.message);

    }

}


const vals = f =>
    Object.fromEntries(new FormData(f));


function bind(id, fn) {

    document.getElementById(id).onsubmit = e => {

        e.preventDefault();

        run(() => fn(vals(e.target)));

    };

}


// ==========================================
// PRODUCT PHOTOGRAPH DISPLAY
// ==========================================

function productImage(p) {

    if (p.image_url) {

        return `

            <img
                class="product-photo"
                src="${esc(p.image_url)}"
                alt="${esc(p.product_name)}"
                loading="lazy"
            >

        `;

    }

    return `

        <div class="emoji">

            ${categoryIcons[p.category_name] || '🛍️'}

        </div>

    `;

}


// ==========================================
// PRODUCT PRICE CALCULATION
// ==========================================

function discountedPrice(p) {

    return (

        Number(p.price)

        * (1 - Number(p.discount || 0) / 100)

    ).toFixed(2);

}


// ==========================================
// PRODUCT CARD
// ==========================================

function productCard(p) {

    const id = Number(p.product_id);

    return `

        <article class="card">

            ${productImage(p)}

            <small>

                ${esc(
                    lang === 'te'
                    ? p.subcategory_name_te
                    : p.subcategory_name
                )}

            </small>

            ${p.distance_km != null ? `

                <span class="distance-badge">

                    📍 ${esc(p.distance_km)} km away

                </span>

            ` : ''}

            <h3>${esc(p.product_name)}</h3>

            <p>

                ${esc(p.brand_name)}

                · ${esc(p.area)}

            </p>

            <p>${esc(p.city)}</p>

            <p>${esc(p.description)}</p>

            <b>₹${discountedPrice(p)}</b>

            ${Number(p.discount) > 0 ? `

                <s>₹${esc(p.price)}</s>

                <span>

                    ${esc(p.discount)}% off

                </span>

            ` : ''}

            <p>

                Stock: ${esc(p.stock_quantity)}

            </p>

            ${p.distance_km != null ? `

                <p>

                    ${p.can_deliver
                        ? '🚚 Delivery available'
                        : 'Delivery unavailable at this distance'}

                </p>

                <p>

                    ${Number(p.pickup_available)
                        ? '🏪 Self pickup available'
                        : ''}

                </p>

            ` : ''}

            <button
                onclick="checkout(${id})"
                ${Number(p.stock_quantity) <= 0
                    ? 'disabled'
                    : ''}
            >

                ${Number(p.stock_quantity) <= 0
                    ? 'Out of stock'
                    : 'Buy Now'}

            </button>

            <button class="add-cart-button" onclick="addToCart(${id}, this)"
                ${Number(p.stock_quantity) <= 0 ? 'disabled' : ''}>
                Add to Cart
            </button>

            ${Number(p.customization_available) ? `

                <button onclick="customize(${id})">

                    Customize

                </button>

            ` : ''}

        </article>

    `;

}


// ==========================================
// SHOPPING PAGE
// ==========================================

async function shop(deals = false) {

    await run(async () => {

        nearbyProducts = null;

        [cats, products] = await Promise.all([

            api('categories'),

            api('products')

        ]);

        main.innerHTML = `

            <h2>

                ${deals
                    ? 'Special Deals'
                    : lang === 'te'
                        ? 'వర్గాలు'
                        : 'Explore Categories'}

            </h2>

            <section
                id="categoryCards"
                class="category-grid"
            ></section>

            <select id="cat">

                <option value="">

                    All categories

                </option>

                ${[
                    ...new Map(
                        cats.map(c => [
                            c.category_name, c
                        ])
                    ).values()
                ].map(c => `

                    <option value="${esc(c.category_name)}">

                        ${esc(
                            lang === 'te'
                            ? c.category_name_te
                            : c.category_name
                        )}

                    </option>

                `).join('')}

            </select>

            <select id="sub"></select>

            <input
                id="search"
                placeholder="Search products / brands"
            >

            <input
                id="area"
                placeholder="Locality or city"
            >

            <section class="location-controls">

                <h3>📍 Shop near your location</h3>

                <button id="useLocation">

                    Use My Location

                </button>

                <select id="locationRadius">

                    <option value="2">
                        Within 2 km
                    </option>

                    <option value="5" selected>
                        Within 5 km
                    </option>

                    <option value="10">
                        Within 10 km
                    </option>

                    <option value="20">
                        Within 20 km
                    </option>

                    <option value="50">
                        Within 50 km
                    </option>

                </select>

                <button id="showAll">

                    Show All Products

                </button>

                <p id="locationStatus">

                    Enable location to find nearby sellers.

                </p>

            </section>

            <div class="grid" id="results"></div>

        `;


        const cat = document.getElementById('cat');

        const sub = document.getElementById('sub');

        const search = document.getElementById('search');

        const area = document.getElementById('area');


        // ==================================
        // FILTER PRODUCTS
        // ==================================

        function render() {

            const searchText =
                search.value.toLowerCase().trim();

            const areaText =
                area.value.toLowerCase().trim();

            const source =
                nearbyProducts ?? products;

            const filtered = source.filter(p =>

                (!deals || Number(p.discount) > 0)

                && (!cat.value
                    || p.category_name === cat.value)

                && (!sub.value
                    || p.subcategory_id == sub.value)

                && [

                    p.product_name,

                    p.brand_name,

                    p.description

                ].join(' ')
                    .toLowerCase()
                    .includes(searchText)

                && [

                    p.area,

                    p.city

                ].join(' ')
                    .toLowerCase()
                    .includes(areaText)

            );

            document.getElementById(
                'results'
            ).innerHTML = filtered.map(

                productCard

            ).join('') || `

                <p>

                    No matching products found.

                </p>

            `;

            if (nearbyProducts !== null) {

                document.getElementById(
                    'locationStatus'
                ).textContent =

                    `${filtered.length} matching nearby products found`;

            }

        }


        // ==================================
        // SUBCATEGORY FILTER
        // ==================================

        function subs() {

            sub.innerHTML = `

                <option value="">

                    All subcategories

                </option>

            ` + cats.filter(c =>

                !cat.value

                || c.category_name === cat.value

            ).map(c => `

                <option value="${c.subcategory_id}">

                    ${esc(
                        lang === 'te'
                        ? c.subcategory_name_te
                        : c.subcategory_name
                    )}

                </option>

            `).join('');

            render();

        }


        cat.onchange = subs;

        sub.onchange = render;

        search.oninput = render;

        area.oninput = render;


        // ==================================
        // CATEGORY CARDS
        // ==================================

        const categorySection =
            document.getElementById('categoryCards');

        Array.from(cat.options).forEach(option => {

            if (!option.value) return;

            const card =
                document.createElement('button');

            card.type = 'button';

            card.className = 'category-card';

            card.innerHTML = `

                <span class="category-icon">

                    ${categoryIcons[option.value] || '🛍️'}

                </span>

                <strong>

                    ${esc(option.textContent)}

                </strong>

            `;

            card.onclick = () => {

                cat.value = option.value;

                subs();

                document.getElementById(
                    'results'
                ).scrollIntoView({

                    behavior: 'smooth'

                });

            };

            categorySection.appendChild(card);

        });


        // ==================================
        // LOCATION-BASED FILTERING
        // ==================================

        let locationRequest = 0;

        async function loadNearby() {

            if (!customerLocation) return;

            const requestId = ++locationRequest;

            const radius = document.getElementById(
                'locationRadius'
            ).value;

            const status = document.getElementById(
                'locationStatus'
            );

            status.textContent =
                'Finding nearby products...';

            try {

                const rows = await api(

                    `nearby?lat=${customerLocation.latitude}`

                    + `&lon=${customerLocation.longitude}`

                    + `&radius=${radius}`

                );

                if (

                    requestId !== locationRequest

                    || !status.isConnected

                ) return;

                nearbyProducts = rows;

                render();

            } catch (e) {

                if (status.isConnected) {

                    status.textContent =
                        'Unable to load nearby products.';

                }

                alert(e.message);

            }

        }


        // ==================================
        // GET CUSTOMER GPS LOCATION
        // ==================================

        document.getElementById(
            'useLocation'
        ).onclick = () => {

            if (!navigator.geolocation) {

                alert(
                    'Location is not supported by your browser.'
                );

                return;

            }

            const status = document.getElementById(
                'locationStatus'
            );

            status.textContent =
                'Requesting location permission...';

            const requestId = ++locationRequest;

            navigator.geolocation.getCurrentPosition(

                async position => {

                    if (

                        !status.isConnected

                        || requestId !== locationRequest

                    ) return;

                    customerLocation = {

                        latitude:
                            position.coords.latitude,

                        longitude:
                            position.coords.longitude

                    };

                    await loadNearby();

                },

                () => {

                    if (

                        !status.isConnected

                        || requestId !== locationRequest

                    ) return;

                    status.textContent =

                        'Location unavailable. Search using locality.';

                    alert(

                        'Please allow location permission '

                        + 'or search manually by locality.'

                    );

                },

                {

                    enableHighAccuracy: true,

                    timeout: 15000,

                    maximumAge: 60000

                }

            );

        };


        document.getElementById(
            'locationRadius'
        ).onchange = () => {

            if (customerLocation) {

                loadNearby();

            } else {

                document.getElementById(
                    'useLocation'
                ).click();

            }

        };


        document.getElementById(
            'showAll'
        ).onclick = () => {

            locationRequest++;

            nearbyProducts = null;

            document.getElementById(
                'locationStatus'
            ).textContent =

                'Showing all available products.';

            render();

        };

        subs();
        await updateCartCount();

    });

}


// ==========================================
// CUSTOMER AND SELLER ACCOUNT
// ==========================================

async function account() {

    await run(async () => {

        const m = await api('me');
        await updateCartCount();

        if (m.role) {

            main.innerHTML = `

                <h2>

                    ${esc(m.role)} Dashboard

                </h2>

                <button onclick="logout()">

                    Logout

                </button>

                <button onclick="orders()">

                    Orders

                </button>

                ${m.role === 'customer' ? '<button onclick="cart()">My Shopping Cart</button>' : ''}
                <div id="seller"></div>

            `;

            if (m.role === 'seller') {

                await seller();

            }

            return;

        }

        main.innerHTML = `

            <h2>Login</h2>

            <form id="login">

                <input
                    name="email"
                    type="email"
                    required
                    placeholder="Email"
                >

                <input
                    name="password"
                    type="password"
                    required
                    placeholder="Password"
                >

                <button type="submit">

                    Login

                </button>

            </form>

            <h2>Create New Account</h2>

            <form id="reg">

                <input
                    name="name"
                    required
                    placeholder="Full name"
                >

                <input
                    name="email"
                    type="email"
                    required
                    placeholder="Email"
                >

                <input
                    name="password"
                    type="password"
                    minlength="8"
                    required
                    placeholder="Password"
                >

                <select name="role">

                    <option value="customer">

                        Customer

                    </option>

                    <option value="seller">

                        Homemaker / Seller

                    </option>

                </select>

                <input
                    name="brand"
                    placeholder="Brand name"
                >

                <input
                    name="area"
                    placeholder="Locality"
                >

                <input
                    name="city"
                    placeholder="City"
                >

                <button type="submit">

                    Register

                </button>

            </form>

        `;

        bind('login', async d => {

            await api('login', 'POST', d);

            await account();

        });

        bind('reg', async d => {

            await api('register', 'POST', d);

            alert(
                'Registration successful. Please login.'
            );

            document.getElementById('reg').reset();

        });

    });

}


// ==========================================
// LOGOUT
// ==========================================

async function logout() {

    await run(async () => {

        await api('logout', 'POST');

        customerLocation = null;

        nearbyProducts = null;

        await account();

    });

}


// ==========================================
// SELLER BUSINESS LOCATION
// ==========================================

function saveBusinessLocation() {

    if (!navigator.geolocation) {

        alert('Location is not supported.');

        return;

    }

    const confirmed = confirm(

        'Are you currently at your business location? '

        + 'Save this location for nearby shopping '

        + 'and delivery distance calculations?'

    );

    if (!confirmed) return;

    navigator.geolocation.getCurrentPosition(

        position => run(async () => {

            await api(

                'seller/location',

                'POST',

                {

                    latitude:
                        position.coords.latitude,

                    longitude:
                        position.coords.longitude

                }

            );

            alert(
                'Business location saved successfully.'
            );

        }),

        () => {

            alert(
                'Please allow location permission.'
            );

        },

        {

            enableHighAccuracy: true,

            timeout: 15000

        }

    );

}


// ==========================================
// SELLER DASHBOARD
// ==========================================

async function seller() {

    const [c, p] = await Promise.all([

        api('categories'),

        api('seller')

    ]);

    const section =
        document.getElementById('seller');

    if (!section) return;

    section.innerHTML = `

        <h2>Business Management</h2>

        <section class="location-controls">

            <h3>📍 Business Location</h3>

            <p>

                Save your business location so nearby
                customers can discover your products.

            </p>

            <button
                id="sellerLocationButton"
                onclick="saveBusinessLocation()"
            >

                Save My Business Location

            </button>

        </section>

        <h2>Add New Product</h2>

        <form id="add">

            <label>Category and Subcategory</label>

            <select name="subcategory">

                ${c.map(x => `

                    <option value="${x.subcategory_id}">

                        ${esc(x.category_name)}

                        /

                        ${esc(x.subcategory_name)}

                    </option>

                `).join('')}

            </select>

            <label>Product Name</label>

            <input
                name="name"
                required
                placeholder="Product name"
            >

            <label>Product Description</label>

            <textarea
                name="description"
                placeholder="Describe your product"
            ></textarea>

            <label>Product Photograph</label>

            <input
                type="file"
                id="productImage"
                accept="image/jpeg,image/png,image/webp"
            >

            <small>

                JPG, PNG or WebP. Maximum size 5 MB.

            </small>

            <img
                id="imagePreview"
                alt="Product photograph preview"
                hidden
            >

            <label>Price (₹)</label>

            <input
                name="price"
                type="number"
                min="0.01"
                step="0.01"
                required
                placeholder="Price"
            >

            <label>Stock Quantity</label>

            <input
                name="stock"
                type="number"
                min="0"
                required
                placeholder="Stock"
            >

            <label>Unit</label>

            <input
                name="unit"
                placeholder="250g / 1 piece / 1 box"
            >

            <label>Discount Percentage</label>

            <input
                name="discount"
                type="number"
                min="0"
                max="100"
                step="0.01"
                value="0"
            >

            <label>Preparation Days</label>

            <input
                name="prep"
                type="number"
                min="0"
                value="0"
            >

            <label>

                <input
                    type="checkbox"
                    name="same_day"
                >

                Same-day delivery available

            </label>

            <label>

                <input
                    type="checkbox"
                    name="custom"
                >

                Product customization available

            </label>

            <button type="submit">

                Add Product

            </button>

        </form>

        <h2>My Product Listings</h2>

        ${p.map(x => `

            <div class="card">

                ${productImage(x)}

                <h3>${esc(x.product_name)}</h3>

                <p>Price: ₹${esc(x.price)}</p>

                <p>Stock: ${esc(x.stock_quantity)}</p>

                ${Number(x.is_available) ? `

                    <button onclick="removeProduct(
                        ${Number(x.product_id)}
                    )">

                        Remove Product

                    </button>

                ` : '<p>Inactive</p>'}

            </div>

        `).join('') || '<p>No products added yet.</p>'}

    `;


    // ======================================
    // PHOTOGRAPH PREVIEW
    // ======================================

    const input =
        document.getElementById('productImage');

    const preview =
        document.getElementById('imagePreview');

    let previewURL = null;

    input.onchange = () => {

        if (previewURL) {

            URL.revokeObjectURL(previewURL);

            previewURL = null;

        }

        preview.hidden = true;

        preview.removeAttribute('src');

        const file = input.files[0];

        if (!file) return;

        if (![

            'image/jpeg',

            'image/png',

            'image/webp'

        ].includes(file.type)) {

            alert('Please select JPG, PNG or WebP.');

            input.value = '';

            return;

        }

        if (file.size > 5 * 1024 * 1024) {

            alert('Maximum photograph size is 5 MB.');

            input.value = '';

            return;

        }

        previewURL = URL.createObjectURL(file);

        preview.src = previewURL;

        preview.hidden = false;

    };


    // ======================================
    // UPLOAD AND ADD PRODUCT
    // ======================================

    bind('add', async d => {

        const button = document.querySelector(

            '#add button[type="submit"]'

        );

        button.disabled = true;

        button.textContent = 'Adding Product...';

        try {

            const file = input.files[0];

            if (file) {

                const formData = new FormData();

                formData.append('image', file);

                const response = await fetch(

                    '/api/upload-image',

                    {

                        method: 'POST',

                        headers: {

                            'X-HomeKart-Upload': '1'

                        },

                        body: formData

                    }

                );

                const result = await response.json();

                if (!response.ok) {

                    throw new Error(

                        result.error

                        || 'Photograph upload failed'

                    );

                }

                d.image_url = result.image_url;

            }

            await api('seller', 'POST', d);

            if (previewURL) {

                URL.revokeObjectURL(previewURL);

            }

            alert('Product added successfully.');

            await seller();

        } finally {

            button.disabled = false;

            button.textContent = 'Add Product';

        }

    });

}


// ==========================================
// REMOVE PRODUCT
// ==========================================

async function removeProduct(id) {

    if (!confirm('Remove this product?')) return;

    await run(async () => {

        await api(

            `seller/${id}`,

            'DELETE'

        );

        alert('Product removed successfully.');

        await seller();

    });

}


// ==========================================
// CUSTOMER CHECKOUT
// ==========================================

async function checkout(id, initialQuantity = 1, cartId = null) {

    await run(async () => {

        const m = await api('me');

        if (m.role !== 'customer') {

            alert('Please login as a customer.');

            await account();

            return;

        }

        const p = (

            nearbyProducts?.find(
                x => Number(x.product_id) === id
            )

            || products.find(
                x => Number(x.product_id) === id
            )

        );

        if (!p) {

            throw new Error('Product not found.');

        }

        if (!Number.isInteger(initialQuantity) || initialQuantity < 1 || initialQuantity > Math.min(100, Number(p.stock_quantity))) {
            throw new Error('Requested quantity is unavailable.');
        }
        async function finishCartItem() {
            if (cartId === null) return;
            try {
                const current = await api('cart');
                const item = current.items.find(x => Number(x.cart_id) === cartId);
                if (item && Number(item.quantity) === initialQuantity) await api(`cart/${cartId}`, 'DELETE');
                await updateCartCount();
            } catch (e) { console.error(e); alert('Order successful, but cart cleanup failed. Check your cart.'); }
        }
        const today = new Date();

        today.setDate(

            today.getDate()

            + Number(p.preparation_days || 0)

        );

        const minDate = [

            today.getFullYear(),

            String(
                today.getMonth() + 1
            ).padStart(2, '0'),

            String(
                today.getDate()
            ).padStart(2, '0')

        ].join('-');

        const deliveryAllowed =

            p.distance_km == null

            || p.can_deliver;

        const pickupAllowed =

            p.distance_km == null

            || Number(p.pickup_available);

        main.innerHTML = `

            <h2>

                Checkout: ${esc(p.product_name)}

            </h2>

            <div class="card">

                ${productImage(p)}

                <h3>${esc(p.product_name)}</h3>

                <p>${esc(p.brand_name)}</p>

                <b>₹${discountedPrice(p)}</b>

            </div>

            <form id="buy">

                <label>Quantity</label>

                <input
                    name="quantity"
                    id="quantity"
                    type="number"
                    min="1"
                    max="${Math.min(
                        100,
                        Number(p.stock_quantity)
                    )}"
                    value="${initialQuantity}"
                    ${cartId !== null ? "readonly" : ""}
                    required
                >

                <label>Customer Address</label>

                <textarea
                    name="address"
                    required
                    placeholder="Enter full address"
                ></textarea>

                <input
                    name="city"
                    required
                    placeholder="City"
                >

                <label>Delivery Method</label>

                <select name="delivery" required>

                    ${deliveryAllowed ? `

                        <option>Standard</option>

                        ${Number(p.scheduled_delivery)
                            ? '<option>Scheduled</option>'
                            : ''}

                        ${Number(p.same_day_available)
                            ? '<option>Same Day</option>'
                            : ''}

                    ` : ''}

                    ${pickupAllowed
                        ? '<option>Self Pickup</option>'
                        : ''}

                </select>

                <label>Delivery Date</label>

                <input
                    name="day"
                    type="date"
                    min="${minDate}"
                    value="${minDate}"
                    required
                >

                <label>Payment Method</label>

                <select name="method">

                    <option>Cash on Delivery</option>

                    <option>UPI</option>

                    <option>Card</option>

                </select>

                <h3>

                    Estimated Total:

                    <span id="totalPrice">

                        ${money(Number(discountedPrice(p)) * initialQuantity)}

                    </span>

                </h3>

                <button
                    type="submit"
                    ${!deliveryAllowed && !pickupAllowed
                        ? 'disabled'
                        : ''}
                >

                    Place Order / Pay

                </button>

            </form>

        `;


        // ==================================
        // CALCULATE TOTAL PRICE
        // ==================================

        document.getElementById(
            'quantity'
        ).oninput = e => {

            const qty = Number(e.target.value);

            document.getElementById(
                'totalPrice'
            ).textContent =

                '₹' + (

                    Number(discountedPrice(p)) * qty

                ).toFixed(2);

        };


        // ==================================
        // PLACE ORDER
        // ==================================

        bind('buy', async d => {

            const button = document.querySelector(

                '#buy button[type="submit"]'

            );

            button.disabled = true;
            let orderCreated = false;
            try {
                if (d.method !== 'Cash on Delivery' && !window.Razorpay) throw new Error('Payment checkout unavailable. Try again later.');
                const r = await api(

                    'orders',

                    'POST',

                    {

                        ...d,

                        product_id: id

                    }

                );

                orderCreated = true;
                // CASH ON DELIVERY

                if (!r.gateway_order_id) {

                    await finishCartItem();
                    alert('Order placed successfully.');

                    await orders();

                    return;

                }


                // RAZORPAY PAYMENT

                if (!window.Razorpay) {

                    alert(

                        'Payment checkout unavailable. '

                        + 'Your order is pending.'

                    );

                    return;

                }

                const payment = new Razorpay({

                    key: r.key,

                    amount: r.amount,

                    currency: 'INR',

                    order_id: r.gateway_order_id,

                    name: 'HomeKart',

                    description: p.product_name,

                    theme: {

                        color: '#175c42'

                    },

                    handler: x => run(async () => {

                        await api(

                            'verify',

                            'POST',

                            x

                        );

                        await finishCartItem();
                        alert(
                            'Payment verified successfully.'
                        );

                        await orders();

                    }),

                    modal: {

                        ondismiss: () => {

                            alert(

                                'Payment window closed. '

                                + 'Check your order status.'

                            );

                            orders();

                        }

                    }

                });

                payment.on(

                    'payment.failed',

                    () => {

                        alert(

                            'Payment failed. '

                            + 'Check your order status '

                            + 'before attempting another payment.'

                        );

                    }

                );

                payment.open();

            } finally {
                if (!orderCreated) button.disabled = false;
            }

        });

    });

}


// ==========================================
// ORDER HISTORY
// ==========================================

async function orders() {

    await run(async () => {

        const m = await api('me');

        if (!m.role) {

            await account();

            return;

        }

        const rows = await api('orders');

        main.innerHTML = `

            <h2>Order History</h2>

            ${rows.map(o => `

                <div class="card order-card">

                    <h3>

                        Order #${esc(o.order_id)}

                    </h3>

                    <p>

                        Product: ${esc(o.product_name)}

                    </p>

                    <p>

                        Quantity: ${esc(o.quantity)}

                    </p>

                    <b>

                        ₹${esc(o.total_amount)}

                    </b>

                    <p>

                        Order Status:

                        ${esc(o.order_status)}

                    </p>

                    <p>

                        Payment Method:

                        ${esc(o.payment_method)}

                    </p>

                    <p>

                        Payment Status:

                        <strong class="${
                            o.payment_status === 'Paid'
                                ? 'status-paid'
                                : o.payment_status === 'Failed'
                                    ? 'status-failed'
                                    : 'status-pending'
                        }">

                            ${esc(o.payment_status)}

                        </strong>

                    </p>

                </div>

            `).join('') || '<p>No orders available.</p>'}

        `;

    });

}


// ==========================================
// PRODUCT CUSTOMIZATION
// ==========================================

async function customize(id) {

    await run(async () => {

        const m = await api('me');

        if (m.role !== 'customer') {

            alert('Please login as a customer.');

            await account();

            return;

        }

        main.innerHTML = `

            <h2>Product Customization</h2>

            <form id="custom">

                <label>Preferred Language</label>

                <select id="voiceLanguage">

                    <option value="en"
                        ${lang === 'en'
                            ? 'selected'
                            : ''}>

                        English

                    </option>

                    <option value="te"
                        ${lang === 'te'
                            ? 'selected'
                            : ''}>

                        తెలుగు

                    </option>

                </select>

                <label>Customization Requirements</label>

                <textarea
                    id="note"
                    name="note"
                    required
                    placeholder="Describe your requirements"
                ></textarea>

                <button
                    type="button"
                    onclick="voice()"
                >

                    🎤 Voice Input

                </button>

                <button type="submit">

                    Send Request

                </button>

            </form>

        `;

        bind('custom', async d => {

            const selectedLanguage =
                document.getElementById(
                    'voiceLanguage'
                ).value;

            await api(

                'customize',

                'POST',

                {

                    ...d,

                    product_id: id,

                    lang: selectedLanguage

                }

            );

            alert(
                'Customization request submitted.'
            );

            await shop();

        });

    });

}


// ==========================================
// ENGLISH AND TELUGU VOICE RECOGNITION
// ==========================================

function voice() {

    const Recognition =

        window.SpeechRecognition

        || window.webkitSpeechRecognition;

    if (!Recognition) {

        alert(

            'Voice input is not supported. '

            + 'Please type your requirements.'

        );

        return;

    }

    const selectedLanguage =

        document.getElementById(
            'voiceLanguage'
        )?.value || lang;

    const recognition = new Recognition();

    recognition.lang =

        selectedLanguage === 'te'

        ? 'te-IN'

        : 'en-IN';

    recognition.interimResults = false;

    recognition.continuous = false;

    recognition.onresult = e => {

        const note =
            document.getElementById('note');

        if (note) {

            note.value =
                e.results[0][0].transcript;

        }

    };

    recognition.onerror = () => {

        alert(

            'Voice recognition failed. '

            + 'Check microphone permission.'

        );

    };

    try {

        recognition.start();

    } catch (e) {

        alert('Unable to start voice recognition.');

    }

}


// ==========================================
// LANGUAGE SELECTION
// ==========================================

// ==========================================
// HOMEKART TRANSLATION HELPER
// ==========================================

function hkText(key) {

    return translate(key, lang);

}

function hkCategory(category) {

    if (lang === "te") {

        return category.category_name_te
            || category.category_name;

    }

    return category.category_name;

}

function hkSubcategory(subcategory) {

    if (lang === "te") {

        return subcategory.subcategory_name_te
            || subcategory.subcategory_name;

    }

    return subcategory.subcategory_name;

}

// ==========================================
// END TRANSLATION HELPER
// ==========================================

// ==========================================
// HOMEKART DYNAMIC LANGUAGE SUPPORT
// ==========================================

function applyHomeKartTranslations() {

    document.documentElement.lang = lang;

    // Translate text elements

    document.querySelectorAll("[data-i18n]")

        .forEach(element => {

            const key = element.dataset.i18n;

            element.textContent = translate(
                key,
                lang
            );

        });

    // Translate input placeholders

    document.querySelectorAll("[data-i18n-placeholder]")

        .forEach(element => {

            const key =
                element.dataset.i18nPlaceholder;

            element.placeholder = translate(
                key,
                lang
            );

        });

    // Translate element titles

    document.querySelectorAll("[data-i18n-title]")

        .forEach(element => {

            element.title = translate(
                element.dataset.i18nTitle,
                lang
            );

        });

    // Update language dropdown

    const languageSelect =
        document.getElementById("languageSelect");

    if (languageSelect) {

        languageSelect.value = lang;

    }

}


// ==========================================
// CHANGE APPLICATION LANGUAGE
// ==========================================

async function changeLanguage(language) {

    lang = language === "te" ? "te" : "en";

    saveLanguagePreference(lang);

    applyHomeKartTranslations();

    try {

        await shop();

        applyHomeKartTranslations();

        await updateCartCount();

    } catch (error) {

        console.error(
            "Language switching error:",
            error
        );

    }

}


// ==========================================
// RESTORE SAVED LANGUAGE
// ==========================================

function initializeLanguageSupport() {

    lang = getSavedLanguage();

    applyHomeKartTranslations();

    const mainElement =
        document.getElementById("main");

    if (mainElement) {

        const languageObserver =
            new MutationObserver(() => {

                languageObserver.disconnect();

                applyHomeKartTranslations();

                languageObserver.observe(
                    mainElement,
                    {
                        childList: true,
                        subtree: true
                    }
                );

            });

        languageObserver.observe(
            mainElement,
            {
                childList: true,
                subtree: true
            }
        );

    }

}


// ==========================================
// END DYNAMIC LANGUAGE SUPPORT
// ==========================================



// ==========================================
// START HOMEKART APPLICATION
// ==========================================

// SHOPPING CART
function money(n) { return '₹' + Number(n || 0).toFixed(2); }
async function updateCartCount() {
    const badge = document.getElementById('cartCount');
    if (!badge) return;
    try { badge.textContent = (await api('cart/count')).count; }
    catch (e) { badge.textContent = '?'; console.error(e); }
}
async function addToCart(id, button) {
    if (button) button.disabled = true;
    try {
        await run(async () => {
            if ((await api('me')).role !== 'customer') {
                alert('Please login as a customer.'); await account(); return;
            }
            await api('cart', 'POST', {product_id: id, quantity: 1});
            await updateCartCount();
            alert('Product added to cart.');
        });
    } finally { if (button) button.disabled = false; }
}
async function cart() {
    await run(async () => {
        if ((await api('me')).role !== 'customer') {
            alert('Please login as a customer.'); await account(); return;
        }
        const c = await api('cart');
        await updateCartCount();
        main.innerHTML = `<h2>My Shopping Cart</h2>
        ${c.items.length ? `<div class="cart-layout"><div class="cart-items">
        ${c.items.map(p => {
            const id = Number(p.cart_id), qty = Number(p.quantity);
            return `<article class="card cart-item">
            <div class="cart-image">${productImage(p)}</div>
            <div class="cart-details"><h3>${esc(p.product_name)}</h3>
            <p>${esc(p.brand_name)}</p><p>Unit price: ${money(p.price)}</p>
            <p>Discount: ${money(p.discount_amount)}</p>
            <p>Stock: ${esc(p.stock_quantity)}</p>
            ${p.stock_valid ? '' : '<p>Unavailable or insufficient stock. Adjust quantity or remove.</p>'}
            <div class="quantity-control">
            <button onclick="updateCartQuantity(${id}, ${qty-1}, this)" ${qty <= 1 ? 'disabled' : ''}>−</button>
            <strong>${qty}</strong>
            <button onclick="updateCartQuantity(${id}, ${qty+1}, this)" ${!p.stock_valid || qty >= Math.min(100, Number(p.stock_quantity)) ? 'disabled' : ''}>+</button></div>
            <p>Item total: <b>${money(p.final_amount)}</b></p>
            <button onclick="checkoutCartItem(${Number(p.product_id)}, ${qty}, ${id})" ${p.stock_valid ? '' : 'disabled'}>Buy This Item</button>
            <button class="remove-cart-button" onclick="removeCartItem(${id}, this)">Remove</button></div></article>`;
        }).join('')}
        <button onclick="clearCart(this)">Clear Cart</button></div>
        <aside class="card cart-summary"><h3>Order Summary</h3>
        <p>Items: ${esc(c.item_count)}</p><p>Subtotal: ${money(c.subtotal)}</p>
        <p>Discount: ${money(c.discount)}</p><h3>Total: ${money(c.total)}</h3>
        <button class="checkout-button" onclick="checkoutAll()" ${c.items.every(p => p.stock_valid) ? '' : 'disabled'}>Checkout All Products</button><p>Same seller only. COD or demo UPI/card.</p></aside></div>` : '<div class="card">Your cart is empty.</div>'}
        <button onclick="shop()">Continue Shopping</button>`;
    });
}
async function cartMutation(path, method, data, button) {
    if (button) button.disabled = true;
    try { await run(async () => { await api(path, method, data); await updateCartCount(); await cart(); }); }
    finally { if (button) button.disabled = false; }
}
function updateCartQuantity(id, quantity, button) {
    return cartMutation(`cart/${id}`, 'PATCH', {quantity}, button);
}
function removeCartItem(id, button) {
    if (confirm('Remove this item?')) return cartMutation(`cart/${id}`, 'DELETE', {}, button);
}
function clearCart(button) {
    if (confirm('Remove all cart items?')) return cartMutation('cart', 'DELETE', {}, button);
}
async function checkoutCartItem(id, quantity, cartId) {
    await run(async () => { products = await api('products'); await checkout(id, quantity, cartId); });
}
function enableCartButton() {
    const button = document.getElementById('cartButton');
    if (button) { button.disabled = false; button.title = 'Open shopping cart'; button.onclick = cart; }
}
async function initializeHomeKart() {
    enableCartButton();
    await shop();
    await updateCartCount();
}

// MULTIPLE PRODUCT CHECKOUT

// ==========================================
// HOMEKART MULTI-SELLER CHECKOUT
// ==========================================

async function checkoutAll() {

    try {

        const user = await api("me");

        if (user.role !== "customer") {

            alert("Please login as a customer");

            return account();
        }

        const cartData = await api("cart");

        const items = cartData.items || [];

        if (!items.length) {

            alert("Your cart is empty");

            return cart();
        }

        if (items.some(item => !item.stock_valid)) {

            alert(
                "Some products are unavailable. " +
                "Please update your cart."
            );

            return cart();
        }

        // Retrieve complete product information

        const catalog = await api("products");

        // Group products by seller

        const groups = new Map();

        let preparationDays = 0;

        for (const item of items) {

            const product = catalog.find(
                p => Number(p.product_id) ===
                     Number(item.product_id)
            );

            if (!product) {

                alert("A product is unavailable");

                return cart();
            }

            const sellerId = product.business_id;

            preparationDays = Math.max(
                preparationDays,
                Number(product.preparation_days || 0)
            );

            if (!groups.has(sellerId)) {

                groups.set(sellerId, {

                    name: item.brand_name,

                    items: [],

                    total: 0

                });
            }

            const group = groups.get(sellerId);

            group.items.push(item);

            group.total += Number(
                item.final_amount
            );
        }

        // Calculate earliest delivery date

        const deliveryDate = new Date();

        deliveryDate.setDate(
            deliveryDate.getDate() + preparationDays
        );

        const minDate = [

            deliveryDate.getFullYear(),

            String(
                deliveryDate.getMonth() + 1
            ).padStart(2, "0"),

            String(
                deliveryDate.getDate()
            ).padStart(2, "0")

        ].join("-");

        // Format currency

        const formatMoney = amount =>

            Number(amount).toLocaleString(
                "en-IN",
                {
                    style: "currency",
                    currency: "INR"
                }
            );

        // Generate seller-wise product cards

        const sellerHTML = Array.from(
            groups.values()
        ).map(group => `

            <section class="seller-checkout-card">

                <h3>
                    🏪 ${esc(group.name)}
                </h3>

                ${group.items.map(item => `

                    <div class="seller-checkout-item">

                        <div>

                            <strong>
                                ${esc(item.product_name)}
                            </strong>

                            <p>
                                Quantity: ${Number(item.quantity)}
                            </p>

                        </div>

                        <strong>
                            ${formatMoney(item.final_amount)}
                        </strong>

                    </div>

                `).join("")}

                <div class="seller-checkout-total">

                    Seller Total:

                    <strong>
                        ${formatMoney(group.total)}
                    </strong>

                </div>

            </section>

        `).join("");

        // ==================================
        // DISPLAY CHECKOUT PAGE
        // ==================================

        main.innerHTML = `

            <section class="multi-checkout">

                <h1>Complete Your Checkout</h1>

                <p class="checkout-information">

                    You are purchasing from

                    <strong>${groups.size}</strong>

                    business(es).

                    Separate orders will be created
                    for each seller for COD.

                </p>

                <div class="multi-checkout-layout">

                    <div class="multi-checkout-form">

                        <h2>Delivery Details</h2>

                        <form id="multiCheckoutForm">

                            <label>Delivery Address</label>

                            <textarea

                                name="address"

                                placeholder="Enter complete address"

                                required

                            ></textarea>

                            <label>City</label>

                            <input

                                name="city"

                                placeholder="Enter city"

                                required

                            >

                            <label>Delivery Type</label>

                            <select name="delivery" required>

                                <option value="Standard">
                                    Standard Delivery
                                </option>

                                <option value="Scheduled">
                                    Scheduled Delivery
                                </option>

                                <option value="Same Day">
                                    Same Day Delivery
                                </option>

                                <option value="Self Pickup">
                                    Self Pickup
                                </option>

                            </select>

                            <label>Delivery Date</label>

                            <input

                                type="date"

                                name="day"

                                min="${minDate}"

                                value="${minDate}"

                                required

                            >

                            <h2>Payment Method</h2>

                            <select

                                name="method"

                                id="multiPaymentMethod"

                                required

                            >

                                <option value="Cash on Delivery">

                                    Cash on Delivery

                                </option>

                                <option value="UPI Demo">

                                    UPI Demo

                                </option>

                                <option value="Card Demo">

                                    Card Demo

                                </option>

                            </select>

                            <div id="multiDemoSection" hidden>

                                <h3>Demo Payment</h3>

                                <p>

                                    This is a simulated payment.

                                    No real money will be charged.

                                    No Razorpay account is required.

                                </p>

                                <label>Payment Outcome</label>

                                <select name="demo_outcome">

                                    <option value="success">

                                        Simulate Success

                                    </option>

                                    <option value="failure">

                                        Simulate Failure

                                    </option>

                                </select>

                            </div>

                            <button

                                type="submit"

                                id="multiPlaceOrder"

                                class="multi-place-order"

                            >

                                Place Order

                            </button>

                        </form>

                        <button

                            type="button"

                            onclick="cart()"

                            class="back-cart-button"

                        >

                            Back to Cart

                        </button>

                    </div>

                    <div class="multi-checkout-summary">

                        <h2>Order Summary</h2>

                        ${sellerHTML}

                        <div class="combined-summary">

                            <p>

                                Total Sellers:

                                <strong>${groups.size}</strong>

                            </p>

                            <p>

                                Total Items:

                                <strong>
                                    ${Number(cartData.item_count)}
                                </strong>

                            </p>

                            <p>

                                Subtotal:

                                <strong>
                                    ${formatMoney(cartData.subtotal)}
                                </strong>

                            </p>

                            <p class="checkout-savings">

                                Discount:

                                <strong>
                                    -${formatMoney(cartData.discount)}
                                </strong>

                            </p>

                            <hr>

                            <h2>

                                Total:

                                ${formatMoney(cartData.total)}

                            </h2>

                        </div>

                    </div>

                </div>

            </section>

        `;

        // ==================================
        // PAYMENT METHOD SELECTION
        // ==================================

        const paymentMethod = document.getElementById(
            "multiPaymentMethod"
        );

        const demoSection = document.getElementById(
            "multiDemoSection"
        );

        const submitButton = document.getElementById(
            "multiPlaceOrder"
        );

        paymentMethod.addEventListener(
            "change",
            function () {

                const demo = this.value !==
                    "Cash on Delivery";

                demoSection.hidden = !demo;

                submitButton.textContent = demo

                    ? "Simulate Payment"

                    : "Place Order";
            }
        );

        // ==================================
        // CHECKOUT SUBMISSION
        // ==================================

        const form = document.getElementById(
            "multiCheckoutForm"
        );

        const cartSignature = rows =>

            JSON.stringify(

                rows.map(item => [

                    Number(item.product_id),

                    Number(item.quantity),

                    Number(item.final_amount)

                ]).sort((a, b) => a[0] - b[0])

            );

        const originalSignature = cartSignature(items);

        form.addEventListener(
            "submit",
            async function (event) {

                event.preventDefault();

                if (submitButton.disabled) return;

                submitButton.disabled = true;

                submitButton.textContent =
                    "Processing...";

                try {

                    const latestCart = await api("cart");

                    if (

                        cartSignature(
                            latestCart.items || []
                        ) !== originalSignature

                    ) {

                        alert(
                            "Your cart has changed. " +
                            "Please review it again."
                        );

                        return checkoutAll();
                    }

                    const payload = Object.fromEntries(

                        new FormData(form).entries()

                    );

                    const result = await api(

                        "cart/checkout",

                        "POST",

                        payload

                    );

                    // ==========================
                    // DEMO PAYMENT RESULT
                    // ==========================

                    if (result.demo === true) {

                        const success =

                            result.outcome === "success";

                        main.innerHTML = `

                            <section class="multi-order-result">

                                <div class="result-icon">

                                    ${success ? "✅" : "❌"}

                                </div>

                                <h1>

                                    ${success

                                        ? "Demo Payment Successful"

                                        : "Demo Payment Failed"

                                    }

                                </h1>

                                <p>

                                    Reference:

                                    ${esc(result.reference)}

                                </p>

                                <h2>

                                    ${formatMoney(result.total)}

                                </h2>

                                <p>

                                    This is a simulation only.

                                    No money was charged.

                                    No delivery order was created.

                                    Your cart and stock are unchanged.

                                </p>

                                <button onclick="paymentHistory()">

                                    View Payment History

                                </button>

                                <button onclick="checkoutAll()">

                                    Try Again

                                </button>

                                <button onclick="cart()">

                                    Back to Cart

                                </button>

                            </section>

                        `;

                        await updateCartCount();

                        return;
                    }

                    // ==========================
                    // COD ORDER CONFIRMATION
                    // ==========================

                    const orderIds = result.order_ids ||

                        [result.order_id];

                    main.innerHTML = `

                        <section class="multi-order-result">

                            <div class="result-icon">🎉</div>

                            <h1>Order Placed Successfully!</h1>

                            <p>

                                Checkout Reference:

                                ${esc(result.reference || "")}

                            </p>

                            <h2>

                                ${formatMoney(result.total)}

                            </h2>

                            <p>

                                Total Seller Orders:

                                ${orderIds.length}

                            </p>

                            <div class="generated-orders">

                                ${orderIds.map(id => `

                                    <div class="generated-order">

                                        📦 Order #${Number(id)}

                                    </div>

                                `).join("")}

                            </div>

                            <p>

                                Payment Method: Cash on Delivery

                            </p>

                            <button onclick="orders()">

                                View My Orders

                            </button>

                            <button onclick="shop()">

                                Continue Shopping

                            </button>

                        </section>

                    `;

                    await updateCartCount();

                } catch (error) {

                    console.error(error);

                    alert(error.message);

                    submitButton.disabled = false;

                    submitButton.textContent =

                        paymentMethod.value ===
                        "Cash on Delivery"

                        ? "Place Order"

                        : "Simulate Payment";

                }
            }
        );

    } catch (error) {

        console.error(error);

        alert(error.message);
    }
}

// ==========================================
// END MULTI-SELLER CHECKOUT
// ==========================================


// ==========================================
// END OF HOMEKART FRONTEND
// ==========================================

// ==========================================
// CUSTOMER PAYMENT HISTORY
// ==========================================

async function paymentHistory() {

    try {

        const user = await api("me");

        if (user.role !== "customer") {
            alert("Please login as a customer.");
            account();
            return;
        }

        const payments = await api("payment-history");

        const total = payments.length;

        const successful = payments.filter(
            p => p.outcome === "success"
        ).length;

        const failed = payments.filter(
            p => p.outcome === "failure"
        ).length;

        const totalAmount = payments
            .filter(p => p.outcome === "success")
            .reduce(
                (sum, p) => sum + Number(p.amount),
                0
            );

        main.innerHTML = `

        <section class="payment-history">

            <h1>My Payment History</h1>

            <p>View your demo payment transactions.</p>

            <div class="payment-summary-grid">

                <div class="payment-stat">
                    <h3>Total Transactions</h3>
                    <h2>${total}</h2>
                </div>

                <div class="payment-stat">
                    <h3>Successful</h3>
                    <h2 class="payment-success">
                        ${successful}
                    </h2>
                </div>

                <div class="payment-stat">
                    <h3>Failed</h3>
                    <h2 class="payment-failed">
                        ${failed}
                    </h2>
                </div>

                <div class="payment-stat">
                    <h3>Successful Demo Amount</h3>
                    <h2>₹${totalAmount.toFixed(2)}</h2>
                </div>

            </div>

            <div class="payment-notice">
                These are simulated payments.
                No real money has been transferred.
            </div>

            <div class="payment-table-container">

                <table class="payment-table">

                    <thead>
                        <tr>
                            <th>Reference</th>
                            <th>Method</th>
                            <th>Amount</th>
                            <th>Status</th>
                            <th>Date</th>
                        </tr>
                    </thead>

                    <tbody>

                    ${payments.length === 0 ? `

                        <tr>
                            <td colspan="5">
                                No payment transactions found.
                            </td>
                        </tr>

                    ` : payments.map(p => `

                        <tr>

                            <td>${esc(p.reference)}</td>

                            <td>${esc(p.payment_method)}</td>

                            <td>
                                ₹${Number(p.amount).toFixed(2)}
                            </td>

                            <td>
                                <span class="${
                                    p.outcome === "success"
                                    ? "payment-success"
                                    : "payment-failed"
                                }">
                                    ${
                                        p.outcome === "success"
                                        ? "Successful"
                                        : "Failed"
                                    }
                                </span>
                            </td>

                            <td>${esc(p.created_at)}</td>

                        </tr>

                    `).join("")}

                    </tbody>

                </table>

            </div>

            <button onclick="shop()">
                Continue Shopping
            </button>

            <button onclick="account()">
                My Account
            </button>

        </section>
        `;

    } catch (error) {

        console.error(error);

        alert(
            error.message ||
            "Unable to load payment history."
        );

    }

}

// ==========================================
// END PAYMENT HISTORY
// ==========================================


// ==========================================
// START HOMEKART APPLICATION
// ==========================================

// ==========================================
// START HOMEKART APPLICATION
// ==========================================

function startHomeKart() {

    initializeLanguageSupport();

    initializeHomeKart();

}


// ==========================================
// START HOMEKART APPLICATION
// ==========================================

function startHomeKart() {

    initializeLanguageSupport();

    initializeHomeKart();

}

if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        startHomeKart,
        { once: true }
    );

} else {

    startHomeKart();

}

// ==========================================
// END HOMEKART APPLICATION
// ==========================================
// ==========================================
// HOMEKART BILINGUAL BUTTON SUPPORT
// ==========================================

const homeKartLabelKeys = {
    "Add to Cart": "addToCart",
    "Buy Now": "buyNow",
    "Buy This Item": "buyThisItem",
    "Explore Categories": "categories",
    "Continue Shopping": "continueShopping",
    "Checkout All Products": "checkoutAll",
    "My Shopping Cart": "myCart",
    "Order Summary": "orderSummary",
    "Clear Cart": "clearCart",
    "Back to Cart": "backToCart",
    "Complete Your Checkout": "checkout",
    "Customize": "customize",
    "Remove": "remove",
    "Out of stock": "outOfStock",
    "Special Deals": "specialDeals",
    "Use My Location": "useLocation",
    "Show All Products": "showAll",
    "Payment History": "paymentHistory",
    "Place Order": "placeOrder",
    "Login": "login",
    "Logout": "logout",
    "Register": "register",
    "Add Product": "addProduct",
    "Add New Product": "addNewProduct",
    "My Product Listings": "myProducts",
    "Remove Product": "removeProduct",
    "Business Management": "businessManagement",
    "Order History": "orderHistory",
    "Delivery Details": "deliveryDetails",
    "Payment Method": "paymentMethod",
    "Demo Payment": "demoPayment",
    "Try Again": "tryAgain",
    "Send Request": "sendRequest",
    "Product Customization": "productCustomization"
};

function translateHomeKartLabels() {

    const section = document.getElementById("main");

    if (!section) return;

    section.querySelectorAll(
        "button, h1, h2, h3, label"
    ).forEach(element => {

        // Preserve elements containing inputs,
        // icons or other nested HTML.

        if (element.children.length > 0) return;

        const originalText = element.textContent.trim();

        const key =
            element.dataset.hkTranslation ||
            homeKartLabelKeys[originalText];

        if (!key) return;

        element.dataset.hkTranslation = key;

        const translatedText = translate(key, lang);

        if (element.textContent !== translatedText) {

            element.textContent = translatedText;

        }

    });

}

function initializeBilingualLabels() {

    const section = document.getElementById("main");

    if (!section) return;

    const observer = new MutationObserver(() => {

        translateHomeKartLabels();

    });

    observer.observe(section, {
        childList: true,
        subtree: true
    });

    translateHomeKartLabels();

}

if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeBilingualLabels,
        { once: true }
    );

} else {

    initializeBilingualLabels();

}

// ==========================================
// END HOMEKART BILINGUAL BUTTON SUPPORT
// ==========================================

// ==========================================
// HOMEKART ADVANCED BILINGUAL SUPPORT
// ==========================================

const hkAdvancedLabels = {

    "Quantity": "quantity",
    "Customer Address": "deliveryAddress",
    "Delivery Address": "deliveryAddress",
    "Delivery Method": "deliveryType",
    "Delivery Type": "deliveryType",
    "Delivery Date": "deliveryDate",
    "Payment Method": "paymentMethod",
    "Payment Outcome": "paymentOutcome",

    "Cash on Delivery": "cashOnDelivery",
    "UPI Demo": "upiDemo",
    "Card Demo": "cardDemo",
    "Standard": "standardDelivery",
    "Standard Delivery": "standardDelivery",
    "Scheduled": "scheduledDelivery",
    "Scheduled Delivery": "scheduledDelivery",
    "Same Day": "sameDayDelivery",
    "Same Day Delivery": "sameDayDelivery",
    "Self Pickup": "selfPickup",

    "Simulate Success": "simulateSuccess",
    "Simulate Failure": "simulateFailure",
    "Simulate Payment": "simulatePayment",

    "My Payment History": "myPaymentHistory",
    "View Payment History": "paymentHistory",
    "Total Transactions": "totalTransactions",
    "Successful": "successful",
    "Failed": "failed",
    "Successful Demo Amount": "successfulAmount",
    "Reference": "reference",
    "Amount": "amount",
    "Status": "status",
    "Date": "date",

    "Demo Payment Successful": "paymentSuccess",
    "Demo Payment Failed": "paymentFailed",
    "Order Placed Successfully!": "orderSuccess",
    "View My Orders": "viewOrders",

    "Business Location": "businessLocation",
    "Save My Business Location": "saveLocation",
    "Product Name": "productName",
    "Product Description": "productDescription",
    "Product Photograph": "productPhoto",
    "Stock Quantity": "stockQuantity",
    "Price": "price",
    "Price (₹)": "price",
    "Unit": "unit",
    "Preparation Days": "preparationDays",
    "Discount Percentage": "discountPercentage",

    "Create New Account": "createAccount",
    "Customer": "customer",
    "Homemaker / Seller": "seller",
    "customer Dashboard": "customerDashboard",
    "seller Dashboard": "sellerDashboard",

    "All categories": "allCategories",
    "All subcategories": "allSubcategories",

    "Preferred Language": "preferredLanguage",
    "Customization Requirements": "requirements",
    "Send Request": "sendRequest",
    "Processing...": "processing"

};


// ==========================================
// INPUT PLACEHOLDER TRANSLATIONS
// ==========================================

const hkPlaceholderKeys = {

    "Search products / brands": "search",
    "Locality or city": "locality",
    "Locality": "locality",
    "Email": "email",
    "Password": "password",
    "Full name": "fullName",
    "Full Name": "fullName",
    "Brand name": "brandName",
    "City": "city",
    "Enter city": "city",
    "Product name": "productName",
    "Describe your product": "productDescription",
    "Price": "price",
    "Stock": "stock",
    "Enter full address": "enterAddress",
    "Enter complete address": "enterAddress",
    "Describe your requirements": "describeRequirements"

};


// ==========================================
// TRANSLATE ADVANCED INTERFACE
// ==========================================

function translateAdvancedHomeKart() {

    const section = document.getElementById("main");

    if (!section) return;

    section.querySelectorAll(
        "h1, h2, h3, button, label, option, th"
    ).forEach(element => {

        if (element.children.length > 0) return;

        const originalText =
            element.textContent.trim();

        const key =
            element.dataset.hkAdvancedKey ||
            hkAdvancedLabels[originalText];

        if (!key) return;

        element.dataset.hkAdvancedKey = key;

        // Preserve original backend option values.

        if (
            element.tagName === "OPTION" &&
            !element.hasAttribute("value")
        ) {

            element.value = originalText;

        }

        const translatedText = translate(key, lang);

        if (element.textContent !== translatedText) {

            element.textContent = translatedText;

        }

    });


    // Translate input placeholders.

    section.querySelectorAll(
        "input[placeholder], textarea[placeholder]"
    ).forEach(element => {

        const originalPlaceholder =
            element.placeholder;

        const key =
            element.dataset.hkPlaceholderKey ||
            hkPlaceholderKeys[originalPlaceholder];

        if (!key) return;

        element.dataset.hkPlaceholderKey = key;

        const translatedPlaceholder =
            translate(key, lang);

        if (
            element.placeholder !==
            translatedPlaceholder
        ) {

            element.placeholder =
                translatedPlaceholder;

        }

    });

}


// ==========================================
// INITIALIZE ADVANCED LANGUAGE SUPPORT
// ==========================================

function initializeAdvancedLanguageSupport() {

    const section = document.getElementById("main");

    if (!section) return;

    const observer = new MutationObserver(() => {

        translateAdvancedHomeKart();

    });

    observer.observe(section, {

        childList: true,
        subtree: true,
        characterData: true

    });

    translateAdvancedHomeKart();

}


if (document.readyState === "loading") {

    document.addEventListener(

        "DOMContentLoaded",
        initializeAdvancedLanguageSupport,
        { once: true }

    );

} else {

    initializeAdvancedLanguageSupport();

}

// ==========================================
// END ADVANCED BILINGUAL SUPPORT
// ==========================================

// ==========================================
// AUTOMATIC ADMIN DASHBOARD INTEGRATION
// ==========================================

(function () {

    const originalAccount = window.account;

    window.account = async function (...args) {

        try {

            const response = await fetch('/api/me', {
                credentials: 'same-origin',
                cache: 'no-store'
            });

            if (response.ok) {

                const user = await response.json();

                if (
                    user.role === 'admin' &&
                    typeof window.openAdminDashboard === 'function'
                ) {

                    await window.openAdminDashboard();

                    return;
                }
            }

        } catch (error) {

            console.error(
                'Admin dashboard check failed:',
                error
            );
        }

        if (typeof originalAccount === 'function') {

            return originalAccount.apply(this, args);
        }
    };

})();

// ==========================================
// END ADMIN DASHBOARD INTEGRATION
// ==========================================