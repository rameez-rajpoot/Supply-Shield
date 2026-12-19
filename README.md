# SupplyShield AI — Secure Streamlit + Supabase

## Features
- Email/password login using Supabase Auth.
- Two roles: `manager` and `executive_manager`.
- Manager can create requests and decide requests assigned to them.
- Executive manager can see all requests and decide any pending request.
- Approval/rejection requires a comment and is performed through a PostgreSQL RPC.
- Supabase PostgreSQL stores requests, profiles, approval history and audit events.
- Row Level Security (RLS) enforces access at database level.

## 1. Create Supabase project
1. Create a project at https://supabase.com/dashboard.
2. Open Project Settings → API and copy Project URL and anon/public key.
3. Open SQL Editor and run the complete `supabase/schema.sql`.

## 2. Create users
1. Open Authentication → Users → Add user.
2. Create an email/password account for each manager and executive manager.
3. Copy each user's UUID.
4. In SQL Editor, insert profile rows (replace the sample values):

```sql
insert into public.profiles (id, full_name, role)
values
('MANAGER_AUTH_USER_UUID', 'Procurement Manager', 'manager'),
('EXECUTIVE_AUTH_USER_UUID', 'Executive Manager', 'executive_manager');
```

Only an administrator should provision or change roles. Do not expose role assignment in the public app.

## 3. Run locally
Python 3.10+ recommended.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml`:

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_ANON_PUBLIC_KEY"
```

Then run:

```bash
streamlit run app.py
```

On macOS/Linux activate with `source .venv/bin/activate`.

## 4. Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repository.
2. Go to https://share.streamlit.io/ and sign in with GitHub.
3. Create app → select repository → branch `main` → main file `app.py`.
4. In Advanced settings / Secrets, paste:

```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_ANON_PUBLIC_KEY"
```

5. Deploy.

## Role rules
- Manager: create requests; see requests they created or are assigned; approve/reject pending requests assigned to them.
- Executive Manager: see all requests; approve/reject any pending request; see business-wide audit history.
- Decision is atomic in PostgreSQL and cannot be repeated after status leaves `pending`.
- Direct request status updates are not exposed. Approval/rejection uses the `decide_request` RPC.

## Important production notes
- Never put the Supabase `service_role` key in Streamlit secrets or browser-facing code. This app uses the anon/public key and RLS.
- Supabase Auth + RLS are the security boundary; UI role checks are only for presentation.
- The example stores a session token in Streamlit session state. For a production deployment, add session-expiry handling, stronger session management and security review.
- Configure Supabase Auth email confirmation/password policies as appropriate.
- Add tests, backups, monitoring and an administrator workflow before real procurement use.
- This starter records approval decisions; it does not issue purchase orders or contact suppliers.
