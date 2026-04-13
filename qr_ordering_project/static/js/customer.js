let menuData = null;
let cart = {}; // itemId: quantity
let currentOrderId = null;
let pollInterval = null;

document.addEventListener('DOMContentLoaded', () => {
    fetchMenu();
    setupIntersectionObserver();
});

/* ======= API AND RENDERING ======= */

async function fetchMenu() {
    try {
        const response = await fetch(`/api/menu/${RESTAURANT_ID}/`);
        menuData = await response.json();
        renderCategories();
        renderMenu();
        document.getElementById('loader').classList.add('hidden');
        document.getElementById('category-scroller').classList.remove('hidden');
        document.getElementById('menu-content').classList.remove('hidden');
    } catch (e) {
        console.error("Failed to fetch menu:", e);
    }
}

function renderCategories() {
    const scroller = document.getElementById('category-scroller');
    scroller.innerHTML = '';
    if (!menuData.categories) return;

    menuData.categories.forEach((cat, index) => {
        if (cat.items.length === 0) return;
        const pill = document.createElement('div');
        pill.className = `pill ${index === 0 ? 'active' : ''}`;
        pill.id = `pill-cat-${cat.id}`;
        pill.innerText = cat.name;
        pill.onclick = () => {
            document.getElementById(`category-${cat.id}`).scrollIntoView({ behavior: 'smooth', block: 'start' });
        };
        scroller.appendChild(pill);
    });
}

function renderMenu() {
    const container = document.getElementById('menu-content');
    container.innerHTML = '';
    if (!menuData.categories || menuData.categories.length === 0) {
        renderEmptyState(container);
        return;
    }

    menuData.categories.forEach(category => {
        if (category.items.length === 0) return;
        
        const section = document.createElement('div');
        section.className = 'menu-section';
        section.id = `category-${category.id}`;
        section.setAttribute('data-cat-id', category.id);
        
        const title = document.createElement('h2');
        title.className = 'section-title';
        title.innerText = category.name;
        section.appendChild(title);
        
        const grid = document.createElement('div');
        grid.className = 'item-grid';

        category.items.forEach(item => {
            if(!item.is_available) return;
            const itemDiv = document.createElement('div');
            itemDiv.className = 'item-card animate-slide-up';
            
            const qty = cart[item.id] || 0;

            itemDiv.innerHTML = `
                ${item.image ? `<img src="${item.image}" class="item-image" alt="${item.name}">` : `<div class="item-img-placeholder"><i class="fas fa-utensils"></i></div>`}
                <div class="item-details">
                    <div class="item-name">${item.name}</div>
                    <div class="item-desc">${item.description || ''}</div>
                    <div class="item-footer">
                        <div class="item-price">$${item.price}</div>
                        <div class="qty-controls" id="qty-ctrl-${item.id}">
                            ${qty > 0 ? `
                                <button class="qty-btn" onclick="updateQty(${item.id}, -1)">-</button>
                                <span class="qty-count">${qty}</span>
                                <button class="qty-btn" onclick="updateQty(${item.id}, 1)">+</button>
                            ` : `
                                <button class="qty-btn" style="width:auto; padding:0 15px;" onclick="updateQty(${item.id}, 1)">Add</button>
                            `}
                        </div>
                    </div>
                </div>
            `;
            grid.appendChild(itemDiv);
        });
        section.appendChild(grid);
        container.appendChild(section);
    });
}

function renderEmptyState(container) {
    container.innerHTML = `
        <div class="empty-state">
            <i class="fas fa-utensils"></i>
            <h2>Menu coming soon</h2>
            <p>We are currently updating our digital menu. Please check back in a few minutes.</p>
        </div>
    `;
}

/* ======= INTERSECTION OBSERVER ======= */

function setupIntersectionObserver() {
    const observerOptions = {
        root: null,
        rootMargin: '-10% 0px -80% 0px',
        threshold: 0
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const catId = entry.target.getAttribute('data-cat-id');
                updateActivePill(catId);
            }
        });
    }, observerOptions);

    // We'll start observing once sections are rendered
    const interval = setInterval(() => {
        const sections = document.querySelectorAll('.menu-section');
        if (sections.length > 0) {
            sections.forEach(s => observer.observe(s));
            clearInterval(interval);
        }
    }, 500);
}

function updateActivePill(catId) {
    document.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
    const pill = document.getElementById(`pill-cat-${catId}`);
    if (pill) {
        pill.classList.add('active');
        pill.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
    }
}

/* ======= CART LOGIC ======= */

function updateQty(itemId, delta) {
    if (!cart[itemId]) cart[itemId] = 0;
    cart[itemId] += delta;
    if (cart[itemId] <= 0) delete cart[itemId];

    // Play subtle haptic feedback (if supported)
    if (window.navigator.vibrate) window.navigator.vibrate(10);

    updateQtyUI(itemId);
    updateCartFAB();
}

function updateQtyUI(itemId) {
    const ctrl = document.getElementById(`qty-ctrl-${itemId}`);
    if (!ctrl) return;
    const qty = cart[itemId] || 0;

    if (qty > 0) {
        ctrl.innerHTML = `
            <button class="qty-btn" onclick="updateQty(${itemId}, -1)">-</button>
            <span class="qty-count">${qty}</span>
            <button class="qty-btn" onclick="updateQty(${itemId}, 1)">+</button>
        `;
    } else {
        ctrl.innerHTML = `<button class="qty-btn" style="width:auto; padding:0 15px;" onclick="updateQty(${itemId}, 1)">Add</button>`;
    }
}

function updateCartFAB() {
    let count = 0;
    let total = 0;
    
    // Calculate totals
    for (let id in cart) {
        const qty = cart[id];
        count += qty;
        // Find item price
        const item = findItem(id);
        if (item) total += item.price * qty;
    }

    const fab = document.getElementById('cart-fab');
    if (count > 0) {
        fab.classList.remove('hidden');
        document.getElementById('cart-count').innerText = count;
        document.getElementById('cart-total-display').innerText = `$${total.toFixed(2)}`;
    } else {
        fab.classList.add('hidden');
    }
}

function findItem(id) {
    for (let cat of menuData.categories) {
        for (let item of cat.items) {
            if (item.id == id) return item;
        }
    }
    return null;
}

/* ======= MODALS ======= */

function toggleModal(id) {
    document.querySelectorAll('.modal').forEach(m => {
        if (m.id !== id) m.classList.remove('active');
    });
    const modal = document.getElementById(id);
    modal.classList.toggle('active');
    
    if (id === 'cart-modal' && modal.classList.contains('active')) {
        renderCartSummary();
    }
}

function renderCartSummary() {
    const list = document.getElementById('cart-items-list');
    list.innerHTML = '';
    let total = 0;

    for (let id in cart) {
        const item = findItem(id);
        const qty = cart[id];
        total += item.price * qty;

        const div = document.createElement('div');
        div.style = "display: flex; justify-content: space-between; align-items: center; padding: 15px; background: #f8fafc; border-radius: 20px; margin-bottom: 12px;";
        div.innerHTML = `
            <div style="flex: 1;">
                <div style="font-weight: 800;">${item.name}</div>
                <div style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">$${item.price} x ${qty}</div>
            </div>
            <div class="qty-controls">
                <button class="qty-btn" onclick="updateQtyInModal(${id}, -1)">-</button>
                <span class="qty-count">${qty}</span>
                <button class="qty-btn" onclick="updateQtyInModal(${id}, 1)">+</button>
            </div>
        `;
        list.appendChild(div);
    }
    document.getElementById('modal-cart-total').innerText = `$${total.toFixed(2)}`;
}

function updateQtyInModal(id, delta) {
    updateQty(id, delta);
    renderCartSummary();
}

/* ======= ORDERING ======= */

async function confirmOrder() {
    if (Object.keys(cart).length === 0) return;

    toggleModal('cart-modal');
    toggleModal('loading-modal');

    const itemsData = Object.keys(cart).map(id => ({
        id: parseInt(id),
        quantity: cart[id],
        notes: ''
    }));

    try {
        const response = await fetch('/api/order/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({
                restaurant_id: RESTAURANT_ID,
                table_number: TABLE_NUMBER,
                items: itemsData,
                is_paid: false
            })
        });

        const data = await response.json();
        if (response.ok) {
            cart = {};
            updateCartFAB();
            renderMenu(); // refresh item selectors
            
            currentOrderId = data.id;
            document.getElementById('placed-order-id').innerText = `#${currentOrderId}`;
            
            toggleModal('loading-modal');
            updateTimeline('Pending');
            toggleModal('status-modal');

            if (pollInterval) clearInterval(pollInterval);
            pollInterval = setInterval(pollOrderStatus, 5000);
        } else {
            toggleModal('loading-modal');
            alert("Unexpected error. Staff notified.");
        }
    } catch (e) {
        toggleModal('loading-modal');
        alert("Connection lost. Please call staff.");
    }
}

async function pollOrderStatus() {
    if (!currentOrderId) return;
    try {
        const res = await fetch(`/api/order/${currentOrderId}/`);
        if (res.ok) {
            const data = await res.json();
            updateTimeline(data.status);
            if (data.status === 'Completed') clearInterval(pollInterval);
        }
    } catch (e) {}
}

function updateTimeline(status) {
    document.querySelectorAll('.status-step').forEach(s => s.classList.remove('active'));
    document.getElementById('step-pending').classList.add('active');
    if (status === 'Preparing' || status === 'Completed') document.getElementById('step-preparing').classList.add('active');
    if (status === 'Completed') document.getElementById('step-completed').classList.add('active');
}

/* ======= WAITER ======= */

async function callWaiter() {
    const btn = document.querySelector('.btn-call-waiter');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';

    try {
        const response = await fetch('/api/call_waiter/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') },
            body: JSON.stringify({ restaurant_id: RESTAURANT_ID, table_number: TABLE_NUMBER })
        });
        if (response.ok) {
            btn.innerHTML = '<i class="fas fa-check" style="color: #10b981;"></i>';
            setTimeout(() => {
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-concierge-bell"></i>';
            }, 5000);
        }
    } catch (e) {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-concierge-bell"></i>';
    }
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
