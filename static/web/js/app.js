const base = window.location.origin;

async function fetchProducts() {
    try {
        const res = await fetch(base + '/products/');
        const data = await res.json();
        renderProducts(data);
    } catch (err) { showMsg('Failed to load products: ' + err, true); }
}

function renderProducts(products) {
    const container = document.getElementById('products');
    container.innerHTML = '';
    products.forEach(p => {
        const card = document.createElement('article');
        card.className = 'product-card';
        card.innerHTML = `
      <div>
        <h4>${escapeHtml(p.name)}</h4>
        <p>${escapeHtml(p.description)}</p>
      </div>
      <div>
        <div class="product-meta"><span>₹ ${p.price}</span><span>Stock: ${p.stock}</span></div>
        <div class="product-actions">
          <input type="number" min="1" value="1" id="qty_${p.id}">
          <button onclick="addToCart(${p.id})">Add to cart</button>
        </div>
      </div>
    `;
        container.appendChild(card);
    });
}

async function addToCart(productId) {
    const uid = Number(document.getElementById('userId').value) || 1;
    const qty = Number(document.getElementById('qty_' + productId).value) || 1;
    try {
        const res = await fetch(`${base}/cart/${uid}/add`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId, quantity: qty })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || JSON.stringify(data));
        showMsg(`Added to cart — total: ₹${data.cart_total}`);
    } catch (err) { showMsg('Add to cart failed: ' + err.message, true); }
}

async function viewCart() {
    const uid = Number(document.getElementById('userId').value) || 1;
    try {
        const res = await fetch(`${base}/cart/${uid}`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || JSON.stringify(data));
        const el = document.getElementById('cart-items');
        if (!data.items || data.items.length === 0) { el.innerHTML = '<i>Cart is empty</i>'; return; }
        let html = '<ul>';
        data.items.forEach(it => html += `<li>${escapeHtml(it.name)} — ${it.quantity} × ₹${it.price} = ₹${it.subtotal}</li>`);
        html += `</ul><div class="cart-total"><strong>Total: ₹${data.total}</strong></div>`;
        el.innerHTML = html;
    } catch (err) { showMsg('View cart failed: ' + err.message, true); }
}

function showMsg(text, isError = false) {
    const el = document.getElementById('messages');
    el.style.color = isError ? 'crimson' : 'var(--success)';
    el.textContent = text;
    setTimeout(() => el.textContent = '', 5000);
}

function escapeHtml(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": "&#39;" })[c]); }

// Checkout
async function checkout() {
    const uid = Number(document.getElementById('userId').value) || 1;
    const method = document.getElementById('payMethod').value;
    let payload = { payment_method: method };
    if (method === 'card') {
        payload.card = {
            number: document.getElementById('cardNumber').value,
            cvv: document.getElementById('cardCvv').value,
            expiry: document.getElementById('cardExp').value
        };
    } else {
        payload.upi_id = document.getElementById('upiId').value;
    }
    try {
        const res = await fetch(`${base}/orders/${uid}/create`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || JSON.stringify(data));
        showMsg(`Order success! ID: ${data.order_id} Total: ₹${data.total}`);
        viewCart(); fetchProducts();
    } catch (err) { showMsg('Checkout failed: ' + err.message, true); }
}

// Wire up UI
window.addEventListener('load', () => {
    document.getElementById('refreshProducts').addEventListener('click', fetchProducts);
    document.getElementById('viewCart').addEventListener('click', viewCart);
    document.getElementById('checkoutBtn').addEventListener('click', checkout);
    document.getElementById('payMethod').addEventListener('change', e => {
        const v = e.target.value; document.getElementById('cardFields').classList.toggle('hidden', v !== 'card');
        document.getElementById('upiField').classList.toggle('hidden', v === 'card');
    });
    fetchProducts();
});
