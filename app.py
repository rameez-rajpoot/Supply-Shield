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
    for key in ["access_token", "refresh_token", "user_id", "email", "full_name", "role"]:
        st.session_state.pop(key, None)

def render_status_cards(pending, approved, rejected):
    """Pending, Approved, aur Rejected ke clickable hover cards render karta hai."""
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
            req_id = r.get("id")
            rows.append(
                f"<a class='ss-item-link' href='?selected={req_id}' target='_self'>"
                f"<div class='ss-item'>"
                f"<strong>{ref}</strong> — {mat}<br>"
                f"<span>{qty:,} {unit}{cost_str} · {supplier}</span>"
                f"</div>"
                f"</a>"
            )
        return "".join(rows)

    st.markdown("""
    <style>
    .ss-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        margin: 12px 0 24px 0;
    }
    .ss-card {
        position: relative;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px 20px;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .ss-card:hover {
        border-color: #126969;
        box-shadow: 0 6px 18px rgba(18, 105, 105, 0.12);
    }
    .ss-label {
        font-size: 14px;
        color: #64748b;
        margin-bottom: 6px;
        font-weight: 500;
    }
    .ss-count {
        font-size: 36px;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }
    .ss-tooltip {
        visibility: hidden;
        opacity: 0;
        position: absolute;
        top: calc(100% + 8px);
        left: 0;
        width: 100%;
        min-width: 280px;
        max-height: 260px;
        overflow-y: auto;
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 6px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14);
        z-index: 9999;
        transition: opacity 0.2s ease, visibility 0.2s ease;
    }
    .ss-card:hover .ss-tooltip {
        visibility: visible;
        opacity: 1;
    }
    .ss-item-link {
        text-decoration: none !important;
        color: inherit !important;
        display: block;
    }
    .ss-item {
        padding: 8px 10px;
        border-radius: 8px;
        border-bottom: 1px solid #f1f5f9;
        font-size: 13px;
        color: #1e293b;
        line-height: 1.4;
        transition: background 0.15s ease;
    }
    .ss-item:hover {
        background: #f0fdfa;
    }
    .ss-item-link:last-child .ss-item {
        border-bottom: none;
    }
    .ss-item span {
        color: #64748b;
        font-size: 12px;
    }
    .ss-empty {
        padding: 10px;
        font-size: 13px;
        color: #94a3b8;
        font-style: italic;
    }
    </style>
    """, unsafe_allow_html=True)

    html = f"""
    <div class="ss-grid">
        <div class="ss-card">
            <div class="ss-label">Pending</div>
            <div class="ss-count">{len(pending)}</div>
            <div class="ss-tooltip">{build_items_html(pending)}</div>
        </div>
        <div class="ss-card">
            <div class="ss-label">Approved</div>
            <div class="ss-count">{len(approved)}</div>
            <div class="ss-tooltip">{build_items_html(approved)}</div>
        </div>
        <div class="ss-card">
            <div class="ss-label">Rejected</div>
            <div class="ss-count">{len(rejected)}</div>
            <div class="ss-tooltip">{build_items_html(rejected)}</div>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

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
                    if not profile or profile.get("role") not in ["manager", "executive_manager"]:
                        st.session_state.supabase.auth.sign_out()
                        st.error("Your account does not have an authorised SupplyShield role. Contact the administrator.")
                        return
                    st.session_state.access_token = session.access_token
                    st.session_state.refresh_token = session.refresh_token
                    st.session_state.user_id = user.id
                    st.session_state.email = user.email
                    st.session_state.full_name = profile.get("full_name") or user.email
                    st.session_state.role = profile["role"]
                    st.rerun()
                except Exception as exc:
                    st.error("Login failed. Check your credentials or account access.")
                    st.caption(str(exc))

def request_card(row, role, user_id, client):
    request_id = row["id"]
    st.markdown(f"### {row.get('case_id','Request')} · {row.get('material','Material')}")
    status = row.get("status", "pending").replace("_", " ").title()
    st.caption(f"Status: {status}  •  Created: {str(row.get('created_at',''))[:19]}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Quantity", f"{row.get('quantity', 0):,} {row.get('unit','')}")
    c2.metric("Estimated cost", f"PKR {row.get('estimated_cost', 0):,.0f}" if row.get("estimated_cost") is not None else "Not set")
    c3.metric("Shortage date", str(row.get("shortage_date") or "Not specified"))
    st.write(f"**Request details:** {row.get('description') or 'No additional details.'}")
    st.write(f"**Recommended supplier:** {row.get('recommended_supplier') or 'Not selected'}")
    if row.get("status") == "pending":
        can_decide = role == "executive_manager" or (role == "manager" and row.get("assigned_manager") == user_id)
        if can_decide:
            with st.expander("Review and decide", expanded=True):
                comment = st.text_area("Decision comment / reason", key=f"comment_{request_id}")
                a, b = st.columns(2)
                with a:
                    if st.button("Approve request", key=f"approve_{request_id}", type="primary", use_container_width=True):
                        if not comment.strip():
                            st.error("Add a short approval comment before approving.")
                        else:
                            try:
                                client.rpc("decide_request", {"p_request_id": request_id, "p_decision": "approved", "p_comment": comment.strip()}).execute()
                                st.success("Request approved and decision recorded.")
                                st.query_params.clear()
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Approval could not be recorded: {exc}")
                with b:
                    if st.button("Reject request", key=f"reject_{request_id}", use_container_width=True):
                        if not comment.strip():
                            st.error("A rejection reason is required.")
                        else:
                            try:
                                client.rpc("decide_request", {"p_request_id": request_id, "p_decision": "rejected", "p_comment": comment.strip()}).execute()
                                st.warning("Request rejected and reason recorded.")
                                st.query_params.clear()
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Rejection could not be recorded: {exc}")
    elif row.get("decision_comment"):
        st.info(f"Decision note: {row['decision_comment']}")
    st.divider()

def main_app(client):
    role = st.session_state.role
    user_id = st.session_state.user_id
    display_role = "Executive Manager" if role == "executive_manager" else "Manager"
    with st.sidebar:
        st.title("🛡️ SupplyShield")
        st.write(f"**{st.session_state.full_name}**")
        st.caption(f"{display_role} · {st.session_state.email}")
        st.divider()
        page = st.radio("Navigation", ["Dashboard", "New request", "Approvals", "Audit history"] if role == "executive_manager" else ["Dashboard", "New request", "My approvals", "Audit history"])
        st.divider()
        if st.button("Sign out", use_container_width=True):
            try: client.auth.sign_out()
            except Exception: pass
            st.query_params.clear()
            clear_session()
            st.rerun()

    st.title("SupplyShield AI")
    st.caption("Procurement disruption management and approval workspace")
    try:
        query = client.table("requests").select("*").order("created_at", desc=True).execute()
        rows = query.data or []
    except Exception as exc:
        st.error(f"Could not load requests: {exc}")
        st.stop()

    if page == "New request":
        st.subheader("Create procurement request")
        st.caption("Requests are saved to Supabase and start in Pending status. No supplier is contacted and no purchase order is sent.")
        with st.form("new_request"):
            case_id = st.text_input("Case reference", value=f"SS-{pd.Timestamp.now().strftime('%y%m%d%H%M%S')}")
            material = st.selectbox("Material", ["Cotton jersey", "Denim", "Lining", "Thread", "Buttons"])
            quantity = st.number_input("Required quantity", min_value=1, value=1500, step=100)
            unit = st.selectbox("Unit", ["metres", "kg", "pieces"])
            shortage_date = st.date_input("Required before / shortage date", value=date.today())
            supplier = st.text_input("Recommended supplier", placeholder="Supplier name")
            cost = st.number_input("Estimated total cost (PKR)", min_value=0.0, value=0.0, step=1000.0)
            description = st.text_area("Business justification and disruption details")
            submitted = st.form_submit_button("Submit for approval", type="primary")
        if submitted:
            if not description.strip():
                st.error("Add a description so the approver has enough context.")
            else:
                payload = {
                    "case_id": case_id.strip(), "material": material, "quantity": int(quantity), "unit": unit,
                    "shortage_date": str(shortage_date), "recommended_supplier": supplier.strip() or None,
                    "estimated_cost": float(cost) if cost else None, "description": description.strip(),
                    "status": "pending", "created_by": user_id,
                    "assigned_manager": user_id if role == "manager" else None
                }
                try:
                    client.table("requests").insert(payload).execute()
                    st.success("Request submitted and stored in Supabase.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not submit request: {exc}")

    elif page in ["Dashboard", "Approvals", "My approvals"]:
        st.subheader("Executive overview" if role == "executive_manager" else "Manager workspace")
        pending = [r for r in rows if r.get("status") == "pending"]
        approved = [r for r in rows if r.get("status") == "approved"]
        rejected = [r for r in rows if r.get("status") == "rejected"]
        if role == "manager":
            pending = [r for r in pending if r.get("assigned_manager") == user_id]
            approved = [r for r in approved if r.get("assigned_manager") == user_id]
            rejected = [r for r in rejected if r.get("assigned_manager") == user_id]

        # Clickable Hover Cards
        render_status_cards(pending, approved, rejected)

        # Check if user clicked an item from the hover tooltip
        selected_id = st.query_params.get("selected")
        if selected_id:
            selected_rows = [r for r in rows if str(r.get("id")) == str(selected_id)]
            if selected_rows:
                if st.button("← Show all requests"):
                    st.query_params.clear()
                    st.rerun()
                request_card(selected_rows[0], role, user_id, client)
                return

        if page == "Approvals" or page == "My approvals":
            shown = pending
            st.write("Requests waiting for your decision")
        else:
            shown = rows if role == "executive_manager" else [r for r in rows if r.get("created_by") == user_id or r.get("assigned_manager") == user_id]
            st.write("All requests visible to your role")
        if not shown:
            st.info("No requests to display.")
        for row in shown:
            request_card(row, role, user_id, client)

    elif page == "Audit history":
        st.subheader("Decision and activity history")
        try:
            audit = client.table("audit_events").select("*").order("created_at", desc=True).limit(250).execute().data or []
            if role != "executive_manager":
                audit = [a for a in audit if a.get("actor_id") == user_id]
            if audit:
                st.dataframe(pd.DataFrame(audit), use_container_width=True, hide_index=True)
            else:
                st.info("No audit events available for your account.")
        except Exception as exc:
            st.error(f"Could not load audit history: {exc}")

def run():
    try:
        st.session_state.supabase = connect()
        if not st.session_state.get("access_token"):
            login_page()
        else:
            main_app(st.session_state.supabase)
    except Exception as exc:
        st.error("Unable to connect to Supabase. Check your project URL, anon key and database setup.")
        st.caption(str(exc))

run()
