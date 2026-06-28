"""Login / Sign-up page and the sidebar account box.

Institutional (Takshashila-style) look: light theme, maroon/gold accent, a
single centered card. No animations. Rendered full-page by ``app.main()`` when
the visitor is not yet authenticated; once authenticated the existing toolkit
flow runs unchanged.
"""
import streamlit as st

import config
from core import auth
from core.toolkit import PRIMARY, ACCENT

APP_TITLE = "State Geospatial Policy Toolkit"
APP_SUBTITLE = "Secure access for policy research and internal review"


def _login_css():
    st.markdown(
        f"""
        <style>
        /* Hide the sidebar entirely on the login screen */
        section[data-testid="stSidebar"] {{ display:none; }}
        div[data-testid="collapsedControl"] {{ display:none; }}

        .auth-wrap {{ max-width:460px; margin:1.2rem auto .4rem; text-align:center; }}
        .auth-badge {{
            display:inline-block; font-size:.7rem; font-weight:800;
            letter-spacing:.14em; text-transform:uppercase;
            color:{PRIMARY}; border:1px solid #E7D6C2; background:#FBF8F3;
            padding:.2rem .65rem; border-radius:999px; margin-bottom:.7rem;
        }}
        .auth-title {{
            color:{PRIMARY}; font-size:1.7rem; font-weight:800;
            letter-spacing:-0.01em; line-height:1.2; margin:0;
            border-bottom:3px solid {ACCENT}; display:inline-block;
            padding-bottom:.35rem;
        }}
        .auth-sub {{ color:#5A5048; font-size:.95rem; margin:.7rem 0 .2rem; }}
        .auth-card {{
            max-width:460px; margin:0 auto; background:#FFFFFF;
            border:1px solid #ECE5DA; border-radius:14px;
            box-shadow:0 2px 10px rgba(60,30,20,.07); padding:1.2rem 1.4rem 1.4rem;
        }}
        .auth-foot {{
            max-width:460px; margin:1rem auto 0; text-align:center;
            color:#8A8076; font-size:.78rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_login():
    """Full-page login / sign-up. Sets session on success and reruns."""
    _login_css()

    # Scrolling beta notice at the very top of the login screen.
    from core import toolkit
    toolkit.beta_banner()

    st.markdown(
        f"""
        <div class="auth-wrap">
          <div class="auth-badge">🛰️ Policy Toolkit · Secure Login</div>
          <div><span class="auth-title">{APP_TITLE}</span></div>
          <div class="auth-sub">{APP_SUBTITLE}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Center the card in the middle third of the page.
    _, mid, _ = st.columns([1, 1.25, 1])
    with mid:
        with st.container():
            st.markdown('<div class="auth-card">', unsafe_allow_html=True)

            post_email = st.session_state.get("post_signup_email")
            if post_email:
                # Just registered -> force the Sign In step (no auto-login).
                st.success(f"Account created for **{post_email}**. "
                           "Please sign in with your email and password.")
                _sign_in_form(prefill_email=post_email)
                if auth.signup_enabled():
                    if st.button("Create a different account",
                                 key="back_to_signup", use_container_width=True):
                        for k in ("post_signup_email", "si_email", "si_pw"):
                            st.session_state.pop(k, None)
                        st.rerun()
            elif auth.signup_enabled():
                tab_in, tab_up = st.tabs(["Sign In", "Sign Up"])
                with tab_in:
                    _sign_in_form()
                with tab_up:
                    _sign_up_form()
            else:
                st.caption("Sign in with your registered email. Public sign-up is "
                           "currently disabled.")
                _sign_in_form()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="auth-foot">Authorised use only · '
        'For policy research and internal review.</div>',
        unsafe_allow_html=True,
    )


def _sign_in_form(prefill_email: str = ""):
    # Pre-fill the email (e.g. right after sign-up) without clobbering edits.
    if prefill_email and "si_email" not in st.session_state:
        st.session_state["si_email"] = prefill_email
    with st.form("auth_sign_in", clear_on_submit=False):
        email = st.text_input("Email", key="si_email",
                              placeholder="you@department.gov.in")
        password = st.text_input("Password", type="password", key="si_pw",
                                 placeholder="Your password")
        submitted = st.form_submit_button("Sign In", type="primary",
                                          use_container_width=True)
    if submitted:
        ok, msg = auth.sign_in(email, password)
        if ok:
            # Clean up any post-signup state and proceed to the toolkit.
            for k in ("post_signup_email",):
                st.session_state.pop(k, None)
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)


def _sign_up_form():
    with st.form("auth_sign_up", clear_on_submit=False):
        full_name = st.text_input("Full name", key="su_name",
                                  placeholder="e.g. Asha Rao")
        email = st.text_input("Email", key="su_email",
                             placeholder="you@department.gov.in")
        password = st.text_input("Password", type="password", key="su_pw",
                                placeholder="At least 8 characters")
        confirm = st.text_input("Confirm password", type="password", key="su_pw2",
                               placeholder="Re-enter your password")
        st.caption("Password must be at least 8 characters.")
        submitted = st.form_submit_button("Create account", type="primary",
                                          use_container_width=True)
    if submitted:
        ok, msg = auth.sign_up(full_name, email, password, confirm)
        if ok:
            # Registered but NOT logged in -> send them to the Sign In step.
            st.session_state["post_signup_email"] = (email or "").strip().lower()
            # Make sure the sign-in fields start clean for the new email.
            for k in ("si_email", "si_pw"):
                st.session_state.pop(k, None)
            st.rerun()
        else:
            st.error(msg)


# ---------------------------------------------------------------------------
# Sidebar account box (shown once authenticated)
# ---------------------------------------------------------------------------
def sidebar_account():
    """Render the signed-in user's name/email + a logout button in the sidebar."""
    user = auth.current_user()
    if not user:
        return
    name = user.get("full_name") or "Signed in"
    email = user.get("email") or ""
    role = (user.get("role") or "user").title()

    with st.sidebar.container(border=True):
        st.markdown(
            f"<div style='font-weight:700;color:{PRIMARY};'>👤 {name}</div>"
            f"<div style='font-size:.8rem;color:#5A5048;'>{email}</div>"
            f"<div style='font-size:.72rem;color:#8A8076;'>Role: {role}</div>",
            unsafe_allow_html=True,
        )
        if st.button("Log out", key="auth_logout", use_container_width=True):
            auth.logout()
            st.rerun()
    st.sidebar.divider()
