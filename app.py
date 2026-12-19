import os
from datetime import date
import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="SupplyShield AI", page_icon="🛡️", layout="wide")

def get_setting(name, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)

SUPABASE_URL = get_setting("SUPABASE_URL")
SUPABASE_KEY = get_setting("SUPABASE_ANON_KEY")

def connect():
    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error("Supabase settings are missing. Add SUPABASE_URL and SUPABASE_ANON_KEY in Streamlit Secrets.")
        st.stop()
    client = create_client(SUPABASE_URL, SUPABASE_KEY)
    if st.session_state.get("access_token") and st.session_state.get("refresh_token"):
        try:
            client.auth.set_session(st.session_state.access_token, st.session_state.refresh_token)
        except Exception:
            clear_session()
            st.rerun()
    return client

def clear_session():
    for key in ["access_token", "refresh_token", "user_id", "email", "full_name", "role", "status_filter"]:
        st.session_state.pop(key, None)

def render_status_cards(pending, approved, rejected):
    """Hover preview cards + reload-free click buttons via session_state."""
    def build_items_html(items):
        if not items:
            return "<div class='ss-empty'>No requests in this status</div>"
        rows = []
        for r in items:
            ref = r.get("case_id", "Request")
            mat = r.get("material", "Material")
            qty = r.get("quantity", 0)
            unit = r.get("unit", "")
            cost = r.get("estimated_cost")
            cost_str = f" · PKR {float(cost):,.0f}" if cost is not None else ""
            supplier = r.get("recommended_supplier") or "No supplier"
            rows.append(
                f"<div class='ss-item'>"
                f"<strong>{ref}</strong> — {mat}<br>"
                f"<span>{qty:,} {unit}{cost_str} · {supplier}</span>"
                f"</div>"
            )
        return "".join(rows)

    st.markdown("""
    <style>
    .ss-card {
        position: relative;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 8px;
        transition: all 0.2s ease;
    }
    .ss-card:hover {
        border-color: #126969;
        box-shadow: 0 6px 18px rgba(18, 105, 105, 0.12);
    }
    .ss-label {
        font-size: 14px;
        color: #64748b;
        margin-bottom: 4px;
        font-weight: 500;
    }
    .ss-count {
        font-size: 34px;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }
    .ss-tooltip {
        visibility: hidden;
        opacity: 0;
        position: absolute;
        top: calc(100% + 6px);
        left: 0;
        width: 100%;
        min-width: 240px;
        max-height: 220px;
        overflow-y: auto;
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 8px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14);
        z-index: 9999;
        transition: opacity 0.2s ease, visibility 0.2s ease;
    }
    .ss-card:hover .ss-tooltip {
        visibility: visible;
        opacity: 1;
    }
    .ss-item {
        padding: 6px 8px;
        border-bottom: 1px solid #f1f5f9;
        font-size: 13px;
        color: #1e293b;
        line-height: 1.35;
    }
    .ss-item:last-child { border-bottom: none; }
    .ss-item span { color: #64748b; font-size: 12px; }
    .ss-empty {
        padding: 8px;
        font-size: 13px;
        color: #94a3b8;
        font-style: italic;
    }
    </style>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    for col, label, items, status_key in [
        (c1, "Pending", pending, "pending"),
        (c2, "Approved", approved, "approved"),
        (c3, "Rejected", rejected, "rejected"),
    ]:
        with col:
            st.markdown(
                f"<div class='ss-card'>"
                f"<div class='ss-label'>{label}</div>"
                f"<div class='ss-count'>{len(items)}</div>"
                f"<div class='ss-tooltip'>{build_items_html(items)}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            if st.button(f"View {label} ({len(items)})", key=f"btn_filter_{status_key}", use_container_width=True):
                st.session_state.status_filter = status_key
                st.rerun()

def login_page():
    st.markdown("""
    <style>
    .block-container {max-width: 980px; padding-top: 3rem;}
    .hero {background:linear-gradient(120deg,#12344d,#126969);padding:2rem;border-radius:18px;color:white;margin-bottom:1.4rem}
    .hero h1 {color:white;margin:0}
    .hero p {color:#e7f3f1;margin:.4rem 0 0}
    </style>
    """, unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>🛡️ SupplyShield AI</h1><p>Supply Disruption Response & Procurement Approval Portal</p></div>', unsafe_allow_html=True)
    left, right = st.columns([1.1, 1])
    with left:
        st.subheader("Secure access")
        st.write("Sign in with the account created for you by the system administrator.")
        st.caption("Access is controlled by your assigned database role.")
    with right:
        with st.form("login_form"):
            email = st.text_input("Work email", placeholder="name@company.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if submitted:
            if not email.strip() or not password:
                st.error("Enter your email and password.")
            else:
                try:
                    response = st.session_state.supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    user = response.user
                    session = response.session
                    profile_response = st.session_state.supabase.table("profiles").select("full_name, role").eq("id", user.id).single().execute()
                    profile = profile_response.data
                    if not profile or profile.get("role") not in ["manager", "executive
