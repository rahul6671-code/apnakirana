from __future__ import annotations

from datetime import date, time
from typing import Any

import streamlit as st

from business_rules import (
    MAX_DELIVERY_RADIUS_KM,
    PLATFORM_SHARE_PARTNER_RIDER,
    delivery_fee,
    order_total,
    partner_rider_split,
)

st.set_page_config(page_title="ApnaKirana", page_icon="🛒", layout="wide", initial_sidebar_state="expanded")

# ------------------------------ Demo catalogue ------------------------------
STORES = {
    "Shree Ganesh Kirana": {"distance": 0.8, "area": "Your neighbourhood", "rating": "4.8", "emoji": "🏪"},
    "Sai General Store": {"distance": 1.6, "area": "Nearby market", "rating": "4.7", "emoji": "🛍️"},
    "Patel Daily Needs": {"distance": 2.7, "area": "Local shopping lane", "rating": "4.6", "emoji": "🏬"},
}

PRODUCTS = [
    {"id": "rice", "name": "Kolam Rice", "unit": "1 kg", "price": 72, "category": "Staples", "emoji": "🍚", "stock": 24},
    {"id": "atta", "name": "Whole Wheat Atta", "unit": "1 kg", "price": 48, "category": "Staples", "emoji": "🌾", "stock": 17},
    {"id": "dal", "name": "Toor Dal", "unit": "500 g", "price": 68, "category": "Staples", "emoji": "🫘", "stock": 13},
    {"id": "milk", "name": "Toned Milk", "unit": "500 ml", "price": 29, "category": "Dairy", "emoji": "🥛", "stock": 9},
    {"id": "curd", "name": "Fresh Curd", "unit": "400 g", "price": 38, "category": "Dairy", "emoji": "🥣", "stock": 7},
    {"id": "bread", "name": "Milk Bread", "unit": "400 g", "price": 42, "category": "Dairy", "emoji": "🍞", "stock": 8},
    {"id": "chips", "name": "Masala Chips", "unit": "1 pack", "price": 20, "category": "Snacks", "emoji": "🥔", "stock": 32},
    {"id": "biscuits", "name": "Marie Biscuits", "unit": "1 pack", "price": 25, "category": "Snacks", "emoji": "🍪", "stock": 22},
    {"id": "soap", "name": "Bathing Soap", "unit": "1 bar", "price": 35, "category": "Personal Care", "emoji": "🧼", "stock": 11},
    {"id": "detergent", "name": "Detergent Powder", "unit": "500 g", "price": 55, "category": "Household", "emoji": "🫧", "stock": 4},
    {"id": "tomato", "name": "Fresh Tomatoes", "unit": "500 g", "price": 22, "category": "Fresh Produce", "emoji": "🍅", "stock": 15},
    {"id": "onion", "name": "Onions", "unit": "1 kg", "price": 34, "category": "Fresh Produce", "emoji": "🧅", "stock": 12},
]
PRODUCT_BY_ID = {p["id"]: p for p in PRODUCTS}
ORDER_STATES = ["Order received", "Accepted by store", "Preparing", "Picked up", "Out for delivery", "Delivered"]

# ---------------------------------- Styling ----------------------------------
st.markdown(
    """
    <style>
    /* Force a readable light theme even when Streamlit Cloud/browser defaults to dark mode. */
    :root {
        color-scheme: light !important;
        --text-color: #17231d !important;
        --secondary-text-color: #647267 !important;
        --background-color: #f7f9f6 !important;
        --secondary-background-color: #ffffff !important;
        --primary-color: #1f7049 !important;
        --ak-green:#1f7049;
        --ak-pale:#e9f4ed;
    }
    html, body, .stApp, [data-testid="stAppViewContainer"],
    [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
        background-color: #f7f9f6 !important;
        color: #17231d !important;
    }
    section[data-testid="stSidebar"], [data-testid="stSidebarContent"] {
        background-color: #edf3ed !important;
        color: #17231d !important;
    }
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"],
    [data-testid="stSubheader"],
    h1, h2, h3, h4, p, label {
        color: #17231d !important;
    }
    [data-testid="stTabs"] button { color: #405448 !important; }
    [data-testid="stTabs"] button[aria-selected="true"] { color: #1f7049 !important; }
    [data-baseweb="select"] div, [data-baseweb="select"] span,
    [data-baseweb="input"] input, textarea {
        color: #17231d !important;
        background-color: #ffffff !important;
    }
    div.stButton > button:not([kind="primary"]) {
        color: #17231d !important;
        background: #ffffff !important;
        border: 1px solid #d7e2d8 !important;
    }
    div.stButton > button[kind="primary"] {
        color: #ffffff !important;
        background: #1f7049 !important;
        border-color: #1f7049 !important;
    }
    .stApp { background: #f7f9f6; }
    [data-testid="stHeader"] { background: rgba(247,249,246,.92); }
    .block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1450px; }
    h1,h2,h3 { letter-spacing: -.035em; }
    .ak-brand { display:flex; align-items:center; gap:12px; margin-bottom:1rem; }
    .ak-logo { width:44px;height:44px;border-radius:15px;background:#1f7049;color:white;display:flex;align-items:center;justify-content:center;font-size:25px; }
    .ak-brand-name { font-weight:850;font-size:25px;color:#17231d;line-height:1.05; }
    .ak-brand-tag { color:#738077;font-size:10px;letter-spacing:1.7px;font-weight:750; }
    .ak-hero { padding:25px 27px;border-radius:22px;background:linear-gradient(115deg,#e6f1e5,#f1f6e9);border:1px solid #dce9dc;margin:10px 0 22px; }
    .ak-hero-kicker { font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#1f7049;font-weight:850; }
    .ak-hero-title { font-size:32px;line-height:1.1;font-weight:850;color:#1b2e22;margin:8px 0; }
    .ak-muted { color:#6b786e; }
    .ak-pill { display:inline-block;background:white;border:1px solid #e4ece3;border-radius:20px;padding:7px 11px;font-size:11px;font-weight:750;color:#3f654d;margin:4px 4px 4px 0; }
    .ak-product { background:white;border:1px solid #e6ece5;border-radius:17px;padding:14px 15px;min-height:150px;margin-bottom:10px; }
    .ak-emoji { background:#f0f5ee;border-radius:13px;width:52px;height:52px;display:flex;align-items:center;justify-content:center;font-size:28px;margin-bottom:9px; }
    .ak-product-name { font-weight:800;color:#1b2a20;font-size:15px; }
    .ak-small { color:#78847b;font-size:11px; }
    .ak-price { font-weight:850;font-size:16px;color:#1f7049; }
    .ak-card { background:white;border:1px solid #e4ebe3;border-radius:18px;padding:17px 18px;margin-bottom:12px; }
    .ak-status { color:#1f7049;background:#eef6ee;padding:5px 9px;border-radius:15px;font-size:11px;font-weight:800;display:inline-block; }
    div.stButton > button[kind="primary"] { background:#1f7049;border-color:#1f7049; }
    div.stButton > button { border-radius:11px;font-weight:700; }
    div[data-testid="stMetric"] { background:white;padding:14px 16px;border:1px solid #e6ece5;border-radius:15px; }
    div[data-testid="stTabs"] button { font-weight:750; }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state() -> None:
    defaults = {
        "role": "Customer",
        "cart": {},
        "orders": [],
        "inventory": {p["id"]: p["stock"] for p in PRODUCTS},
        "rider_opt_in": True,
        "rider_available": True,
        "rider_radius": "300 metres",
        "next_order_number": 1001,
        "selected_store": list(STORES.keys())[0],
        "last_order_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


def inr(amount: int | float) -> str:
    return f"₹{amount:,.0f}"


def brand() -> None:
    st.markdown(
        '<div class="ak-brand"><div class="ak-logo">🛒</div><div><div class="ak-brand-name">ApnaKirana</div><div class="ak-brand-tag">YOUR NEIGHBOURHOOD, YOUR KIRANA</div></div></div>',
        unsafe_allow_html=True,
    )


def product_stock(product_id: str) -> int:
    return int(st.session_state.inventory.get(product_id, 0))


def add_to_cart(product_id: str) -> None:
    if product_stock(product_id) <= 0:
        st.warning("This item is currently out of stock at the demo store.")
        return
    cart = st.session_state.cart
    cart[product_id] = min(cart.get(product_id, 0) + 1, product_stock(product_id))
    st.session_state.cart = cart


def set_quantity(product_id: str, quantity: int) -> None:
    cart = st.session_state.cart
    if quantity <= 0:
        cart.pop(product_id, None)
    else:
        cart[product_id] = min(quantity, product_stock(product_id))
    st.session_state.cart = cart


def cart_items() -> list[dict[str, Any]]:
    return [
        {**PRODUCT_BY_ID[pid], "quantity": qty}
        for pid, qty in st.session_state.cart.items()
        if pid in PRODUCT_BY_ID and qty > 0
    ]


def customer_view() -> None:
    brand()
    st.markdown(
        '<div class="ak-hero"><div class="ak-hero-kicker">Your local stores, one simple order</div><div class="ak-hero-title">Everyday essentials from<br>the Kirana you trust.</div><div class="ak-muted">Shop nearby. Know your store. Get it delivered to your door.</div><div style="margin-top:12px"><span class="ak-pill">✓ Nearby stores</span><span class="ak-pill">✓ Store transparency</span><span class="ak-pill">✓ Delivery up to 3 km</span></div></div>',
        unsafe_allow_html=True,
    )
    shop_tab, orders_tab = st.tabs(["🛍️ Shop & checkout", "📦 My orders & returns"])

    with shop_tab:
        left, right = st.columns([1.7, 1], gap="large")
        with left:
            st.subheader("Choose your neighbourhood store")
            store_names = list(STORES.keys())
            selected_store = st.selectbox(
                "Nearby Kirana stores",
                store_names,
                index=store_names.index(st.session_state.selected_store),
                format_func=lambda n: f"{STORES[n]['emoji']}  {n}  ·  {STORES[n]['distance']:.1f} km · ★ {STORES[n]['rating']}",
            )
            st.session_state.selected_store = selected_store
            selected = STORES[selected_store]
            st.caption(f"{selected['area']} · Store distance shown is illustrative. Delivery is available within 3 km.")

            st.subheader("Browse products")
            categories = ["All", "Staples", "Dairy", "Snacks", "Household", "Personal Care", "Fresh Produce"]
            category = st.selectbox("Category", categories, label_visibility="collapsed")
            search = st.text_input("Search products", placeholder="Search rice, milk, snacks…")
            filtered = [p for p in PRODUCTS if (category == "All" or p["category"] == category) and search.lower() in p["name"].lower()]
            if not filtered:
                st.info("No products match your search. Try a different item or category.")
            else:
                for start in range(0, len(filtered), 3):
                    cols = st.columns(3, gap="medium")
                    for col, product in zip(cols, filtered[start : start + 3]):
                        with col:
                            stock = product_stock(product["id"])
                            stock_label = "Out of stock" if stock == 0 else ("Low stock" if stock < 5 else "In stock")
                            st.markdown(
                                f'<div class="ak-product"><div class="ak-emoji">{product["emoji"]}</div><div class="ak-product-name">{product["name"]}</div><div class="ak-small">{product["unit"]} · {product["category"]}</div><div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px"><span class="ak-price">{inr(product["price"])}</span><span class="ak-small">{stock_label}</span></div></div>',
                                unsafe_allow_html=True,
                            )
                            if st.button("Add to basket", key=f"add_{product['id']}", disabled=stock == 0, use_container_width=True):
                                add_to_cart(product["id"])
                                st.rerun()

        with right:
            st.markdown('<div class="ak-card">', unsafe_allow_html=True)
            st.subheader("Your basket")
            items = cart_items()
            if not items:
                st.markdown("<div style='padding:24px 5px;text-align:center;color:#78847b'>🧺<br><b>Your basket is empty</b><br><small>Add a few essentials to begin.</small></div>", unsafe_allow_html=True)
            else:
                for item in items:
                    r1, r2 = st.columns([2.2, 1])
                    with r1:
                        st.markdown(f"**{item['emoji']} {item['name']}**  \n<small>{inr(item['price'])} · {item['unit']}</small>", unsafe_allow_html=True)
                    with r2:
                        qty = st.number_input("Qty", min_value=0, max_value=max(1, product_stock(item["id"])), value=item["quantity"], key=f"qty_{item['id']}", label_visibility="collapsed")
                        if qty != item["quantity"]:
                            set_quantity(item["id"], int(qty))
                            st.rerun()
                subtotal = sum(i["price"] * i["quantity"] for i in items)
                st.divider()
                st.markdown(f"**Items subtotal** <span style='float:right'>{inr(subtotal)}</span>", unsafe_allow_html=True)
                st.markdown("**Delivery details**")
                distance = st.slider("Delivery distance", 0.1, MAX_DELIVERY_RADIUS_KM, float(selected["distance"]), 0.1, help="Maximum service radius is 3 km.")
                rider_type = st.radio("Delivery partner", ["Partner Kirana rider", "ApnaKirana rider"], horizontal=False)
                fee = delivery_fee(distance, rider_type)
                mode = st.radio("When should we deliver?", ["As soon as possible", "Schedule delivery"], horizontal=False)
                scheduled_for = None
                if mode == "Schedule delivery":
                    schedule_date = st.date_input("Delivery date", value=date.today())
                    schedule_time = st.time_input("Preferred time", value=time(18, 0))
                    scheduled_for = f"{schedule_date.strftime('%d %b %Y')} at {schedule_time.strftime('%I:%M %p')}"
                st.markdown(f"<div style='display:flex;justify-content:space-between;margin:7px 0;color:#6b786e;font-size:13px'><span>Delivery fee</span><b style='color:#1f7049'>{inr(fee)}</b></div><div style='display:flex;justify-content:space-between;border-top:1px solid #e6ece5;padding-top:12px;margin-top:10px;font-size:18px'><b>Total</b><b>{inr(subtotal + fee)}</b></div>", unsafe_allow_html=True)
                address = st.text_input("Delivery address", placeholder="Flat / building, street, area")
                phone = st.text_input("Contact number (demo)", placeholder="10-digit mobile number", max_chars=10)
                if st.button("Place order", type="primary", use_container_width=True, disabled=not address.strip()):
                    totals = order_total(items, distance, rider_type)
                    order_id = f"AK{st.session_state.next_order_number}"
                    order = {
                        "id": order_id,
                        "store": selected_store,
                        "items": [{"id": i["id"], "name": i["name"], "emoji": i["emoji"], "price": i["price"], "quantity": i["quantity"]} for i in items],
                        "subtotal": totals["subtotal"],
                        "delivery_fee": totals["delivery_fee"],
                        "total": totals["total"],
                        "distance_km": distance,
                        "rider_type": rider_type,
                        "status": ORDER_STATES[0],
                        "return_status": "Not requested",
                        "scheduled_for": scheduled_for or "ASAP",
                        "address": address.strip(),
                        "phone": phone.strip(),
                    }
                    st.session_state.orders.insert(0, order)
                    st.session_state.next_order_number += 1
                    st.session_state.cart = {}
                    st.session_state.last_order_message = f"Order {order_id} placed successfully. Your store is {selected_store}."
                    for i in items:
                        st.session_state.inventory[i["id"]] = max(0, product_stock(i["id"]) - i["quantity"])
                    st.rerun()
                st.caption("Demo checkout only. No payment is collected and no delivery is dispatched.")
            st.markdown("</div>", unsafe_allow_html=True)

    with orders_tab:
        if st.session_state.last_order_message:
            st.success(st.session_state.last_order_message)
        if not st.session_state.orders:
            st.info("Your placed orders will appear here.")
        for order in st.session_state.orders:
            with st.container(border=True):
                top1, top2 = st.columns([3, 1])
                with top1:
                    st.markdown(f"**{order['id']} · {order['store']}**")
                    st.caption(f"{order['scheduled_for']} · {order['rider_type']} · {order['distance_km']:.1f} km")
                with top2:
                    st.markdown(f"<span class='ak-status'>{order['status']}</span>", unsafe_allow_html=True)
                st.write(" · ".join(f"{i['name']} × {i['quantity']}" for i in order["items"]))
                st.markdown(f"**Order total: {inr(order['total'])}**")
                if order["return_status"] == "Not requested" and order["status"] == "Delivered":
                    if st.button("Request return", key=f"return_{order['id']}"):
                        order["return_status"] = "Return requested"
                        st.rerun()
                elif order["return_status"] != "Not requested":
                    st.info(order["return_status"] + " · The store will review this request.")
                else:
                    st.caption("Return requests become available after delivery in this demo.")


def partner_view() -> None:
    brand()
    st.markdown("# Kirana Partner Dashboard")
    st.caption("Shree Ganesh Kirana · Demo store workspace")
    orders = st.session_state.orders
    open_orders = [o for o in orders if o["status"] != "Delivered"]
    delivered_orders = [o for o in orders if o["status"] == "Delivered"]
    revenue = sum(o["subtotal"] for o in delivered_orders)
    low_stock = [p for p in PRODUCTS if product_stock(p["id"]) < 5]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total orders", len(orders))
    m2.metric("Pending orders", len(open_orders))
    m3.metric("Delivered sales", inr(revenue))
    m4.metric("Low-stock items", len(low_stock))

    order_tab, stock_tab, rider_tab, settlement_tab = st.tabs(["📦 Orders", "📋 Inventory", "🛵 Shared rider network", "💳 Transactions & settlement"])
    with order_tab:
        st.subheader("Manage incoming orders")
        if not orders:
            st.info("New customer orders will appear here. Place an order in the Customer experience to test this screen.")
        for order in orders:
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.markdown(f"**{order['id']} · {order['store']}**")
                    st.caption(f"{order['scheduled_for']} · {order['rider_type']} · {order['distance_km']:.1f} km")
                    st.write(" · ".join(f"{i['name']} × {i['quantity']}" for i in order["items"]))
                    st.write(f"Order value: **{inr(order['subtotal'])}** · Delivery collected: **{inr(order['delivery_fee'])}**")
                    if order["return_status"] != "Not requested":
                        st.warning(f"Customer service: {order['return_status']}")
                with right:
                    st.markdown(f"<span class='ak-status'>{order['status']}</span>", unsafe_allow_html=True)
                    new_status = st.selectbox("Update status", ORDER_STATES, index=ORDER_STATES.index(order["status"]), key=f"status_{order['id']}")
                    if st.button("Save status", key=f"save_{order['id']}", use_container_width=True):
                        order["status"] = new_status
                        st.rerun()

    with stock_tab:
        st.subheader("Stock and inventory")
        st.caption("Adjust stock quantities. Items below 5 units are flagged for attention.")
        for product in PRODUCTS:
            a, b, c, d = st.columns([2.5, 1, 1, 1.2])
            with a:
                st.markdown(f"**{product['emoji']} {product['name']}**  \n<small>{product['unit']} · {product['category']}</small>", unsafe_allow_html=True)
            with b:
                st.write(f"{inr(product['price'])}")
            with c:
                st.write(f"**{product_stock(product['id'])}** units")
            with d:
                if st.button("Edit stock", key=f"edit_{product['id']}"):
                    st.session_state[f"editing_{product['id']}"] = not st.session_state.get(f"editing_{product['id']}", False)
            if st.session_state.get(f"editing_{product['id']}", False):
                e1, e2 = st.columns([1, 3])
                with e1:
                    new_stock = st.number_input("New quantity", 0, 999, product_stock(product["id"]), key=f"stock_input_{product['id']}")
                with e2:
                    if st.button("Save inventory", key=f"save_stock_{product['id']}"):
                        st.session_state.inventory[product["id"]] = int(new_stock)
                        st.session_state[f"editing_{product['id']}"] = False
                        st.rerun()
            if product_stock(product["id"]) < 5:
                st.caption(f"⚠️ Low stock: {product_stock(product['id'])} remaining")
            st.divider()

    with rider_tab:
        st.subheader("Neighbourhood shared rider network")
        st.write("When your own rider is free, the store can opt in to deliver nearby partner-store orders. Participation is optional.")
        st.session_state.rider_opt_in = st.toggle("Participate in shared rider network", value=st.session_state.rider_opt_in)
        st.session_state.rider_available = st.toggle("My rider is currently available", value=st.session_state.rider_available, disabled=not st.session_state.rider_opt_in)
        st.session_state.rider_radius = st.radio("Nearby order matching radius", ["200 metres", "300 metres", "400 metres"], index=["200 metres", "300 metres", "400 metres"].index(st.session_state.rider_radius), horizontal=True, disabled=not st.session_state.rider_opt_in)
        if st.session_state.rider_opt_in and st.session_state.rider_available:
            st.success(f"Your rider is marked available for nearby requests within {st.session_state.rider_radius}.")
        elif st.session_state.rider_opt_in:
            st.info("You are opted in, but your rider is marked unavailable right now.")
        else:
            st.info("Your store is not participating at the moment.")
        st.caption("The demo shows opt-in availability only. Live rider matching, location sharing and dispatch are not connected.")

    with settlement_tab:
        st.subheader("Delivery economics and transactions")
        if not orders:
            st.info("Transactions will appear here after a test order is placed.")
        else:
            rows = []
            for order in orders:
                share = partner_rider_split(order["distance_km"]) if order["rider_type"] == "Partner Kirana rider" else None
                rows.append({
                    "Order": order["id"],
                    "Status": order["status"],
                    "Items subtotal": inr(order["subtotal"]),
                    "Delivery fee": inr(order["delivery_fee"]),
                    "ApnaKirana share": inr(share["platform_share"]) if share else "Not defined for this rider type",
                    "Store/rider pool": inr(share["store_or_rider_pool"]) if share else "—",
                    "Order total": inr(order["total"]),
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)
            st.markdown("**Partner Kirana rider fee split**")
            st.write(f"For Partner Kirana rider deliveries, ApnaKirana retains a fixed **{inr(PLATFORM_SHARE_PARTNER_RIDER)}** from the delivery fee. The remainder goes to the store/rider pool; the store decides its own rider payout arrangement.")
            st.caption("ApnaKirana rider payout economics are intentionally left unspecified in this prototype. No real settlement or payment is processed.")


def main() -> None:
    with st.sidebar:
        st.markdown("### 🛒 ApnaKirana")
        st.caption("Interactive product prototype")
        role = st.radio("Switch experience", ["Customer", "Kirana Partner"], index=0 if st.session_state.role == "Customer" else 1)
        st.session_state.role = role
        st.divider()
        st.markdown("**Prototype scope**")
        st.caption("• Local Kirana ordering\n\n• 3 km delivery limit\n\n• Scheduled delivery\n\n• Store and shared-rider workflows")
        st.divider()
        if st.button("Reset demo data", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            init_state()
            st.rerun()
    if st.session_state.role == "Customer":
        customer_view()
    else:
        partner_view()
    st.divider()
    st.caption("ApnaKirana prototype · Illustrative demo data · Not connected to live stores, WhatsApp, payments, maps or rider dispatch.")


if __name__ == "__main__":
    main()
