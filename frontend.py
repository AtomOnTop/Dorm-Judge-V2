"""Dorm Judge: Streamlit frontend.  Run with:  streamlit run frontend.py"""
import streamlit as st

import frontend_utils as api
from frontend_utils import esc, status_badge

st.set_page_config(page_title="Dorm Judge", page_icon="🏛️", layout="wide")

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Public+Sans:wght@400;500;600;700&display=swap');

:root {
  --sage-900: #25382C;
  --sage-800: #2F4536;
  --sage-700: #3F5B47;
  --sage-600: #557A5E;
  --sage-300: #B5C7B0;
  --sage-100: #E6EDDF;
  --ivory: #FAF7EE;
  --ivory-2: #F1EDDD;
  --card: #FFFEFA;
  --line: #E2DCC8;
  --ink: #25302A;
  --muted: #5B665D;
  --ochre: #C08A1E;
  --leaf: #5E9468;
  --clay: #9A3B2E;
  --serif: 'Fraunces', Georgia, 'Times New Roman', serif;
  --sans: 'Public Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

/* Base */
html, body, .stApp, [class*="css"] { font-family: var(--sans); }
.stApp { background: var(--ivory); color: var(--ink); }
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: var(--ivory); }
[data-testid="stHeader"] * { color: var(--sage-800); }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1080px; }
h2, h3, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { font-family: var(--serif); color: var(--sage-800); font-weight: 600; letter-spacing: -0.01em; }
*:focus-visible { outline: 3px solid #7FA286 !important; outline-offset: 2px; }

/* Sidebar */
[data-testid="stSidebar"] { background: var(--sage-800); }
[data-testid="stSidebar"] * { color: #F3F0E4; }
[data-testid="stSidebar"] hr { border-color: rgba(243,240,228,.18); }
.dj-brand { font-family: var(--serif); font-size: 1.5rem; font-weight: 600; margin-bottom: .1rem; color: #FFFDF5 !important; }
.dj-brand-sub { font-size: .82rem; color: #C5D2C0 !important; margin-bottom: 1.2rem; }
.dj-user { background: rgba(255,253,245,.09); border: 1px solid rgba(255,253,245,.14); border-radius: 10px; padding: .65rem .85rem; margin-bottom: 1rem; font-size: .85rem; line-height: 1.4; }
.dj-user b { color: #FFFDF5; font-weight: 600; }

/* Sidebar navigation */
[data-testid="stSidebar"] [role="radiogroup"] { gap: .15rem; }
[data-testid="stSidebar"] [role="radiogroup"] label { padding: .5rem .75rem; border-radius: 8px; width: 100%; cursor: pointer; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255,253,245,.08); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--ivory); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * { color: var(--sage-900) !important; font-weight: 600; }
/* hide the round radio marker; the highlighted row shows the current page */
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child { display: none; }
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child { display: none; }

/* Page header */
.dj-title { font-family: var(--serif); font-size: 2rem; font-weight: 600; color: var(--sage-800); letter-spacing: -0.015em; line-height: 1.2; margin: 0; }
.dj-subtitle { color: var(--muted); margin: .3rem 0 1.5rem 0; max-width: 70ch; line-height: 1.5; }

/* Metric cards */
.dj-metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 1rem; margin-bottom: 1.6rem; }
.dj-metric { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 1rem 1.15rem; border-left: 5px solid var(--sage-700); }
.dj-metric-value { font-family: var(--serif); font-size: 2.1rem; font-weight: 600; line-height: 1.1; color: var(--sage-900); }
.dj-metric-label { color: var(--muted); font-size: .9rem; margin-top: .25rem; }
.dj-sage  { border-left-color: var(--sage-700); }
.dj-ochre { border-left-color: var(--ochre); }
.dj-leaf  { border-left-color: var(--leaf); }

/* Badges (text colours chosen for at least 4.5:1 contrast on their backgrounds) */
.dj-badge { display: inline-block; padding: .15rem .7rem; border-radius: 999px; font-size: .8rem; font-weight: 600; white-space: nowrap; border: 1px solid transparent; }
.dj-badge-amber { background: #F6E8C3; color: #6B4605; border-color: #E8D49A; }
.dj-badge-green { background: #DCEAD6; color: #264B31; border-color: #BCD4B3; }
.dj-badge-blue  { background: #ECE8D6; color: #36453B; border-color: #D3CCB0; }
.dj-badge-slate { background: #ECEAE0; color: #4A5249; border-color: #D8D5C5; }

/* Issues and comments */
.dj-issue-title { font-weight: 600; font-size: 1.02rem; color: var(--sage-900); }
.dj-meta { color: var(--muted); font-size: .85rem; margin-top: .1rem; }
.dj-body { white-space: pre-wrap; line-height: 1.6; margin: .6rem 0; max-width: 72ch; color: var(--ink); }
.dj-comment-head { font-weight: 600; color: var(--sage-800); }
.dj-empty { background: var(--card); border: 1px dashed var(--sage-300); border-radius: 12px; padding: 1.6rem; text-align: center; color: var(--muted); }
.dj-login-title { font-family: var(--serif); font-size: 2.2rem; font-weight: 600; color: var(--sage-800); margin-bottom: .2rem; letter-spacing: -0.015em; }

/* Bordered containers act as cards */
[data-testid="stVerticalBlockBorderWrapper"] { background: var(--card); border-color: var(--line) !important; border-radius: 12px; }

/* Buttons */
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"], .stButton button[kind="primary"] {
  background: var(--sage-700); border: 1px solid var(--sage-700); color: #FFFDF5; font-weight: 600; border-radius: 8px;
}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover { background: var(--sage-800); border-color: var(--sage-800); color: #FFFDF5; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"], .stButton button[kind="secondary"] {
  background: var(--card); border: 1px solid var(--sage-300); color: var(--sage-800); font-weight: 600; border-radius: 8px;
}
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover { background: var(--sage-100); border-color: var(--sage-600); color: var(--sage-900); }
.stButton button:disabled, .stFormSubmitButton button:disabled { opacity: .5; }
[data-testid="stSidebar"] .stButton button { background: transparent; border: 1px solid rgba(255,253,245,.4); color: #FFFDF5; width: 100%; }
[data-testid="stSidebar"] .stButton button:hover { background: rgba(255,253,245,.1); border-color: #FFFDF5; }

/* Inputs */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div { background: var(--card) !important; border-color: var(--line) !important; border-radius: 8px !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within { border-color: var(--sage-600) !important; }
/* Make text boxes light and readable even if Streamlit is in its dark theme */
div:has(> textarea), div:has(> input) { background-color: var(--card) !important; }
textarea, input, [data-baseweb="select"] * { color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important; caret-color: var(--ink); }
[data-testid="stTextAreaRootElement"] div[class*="Counter"], [data-testid="InputInstructions"] { color: var(--muted) !important; }
label p { color: var(--sage-900); font-weight: 500; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--muted) !important; }
[data-testid="stAppDeployButton"], .stDeployButton { display: none; }
[data-baseweb="base-input"] { background: var(--card) !important; }
input::placeholder, textarea::placeholder { color: #6E776F !important; -webkit-text-fill-color: #6E776F !important; opacity: 1; }
/* Checkbox: light box with a sage border; sage fill when ticked */
[data-testid="stCheckbox"] label > div:first-of-type { background-color: var(--card) !important; border: 2px solid var(--sage-600) !important; }
[data-testid="stCheckbox"][data-selected="true"] label > div:first-of-type { background-color: var(--sage-700) !important; border-color: var(--sage-700) !important; }
[data-testid="stCheckbox"] label span, [data-testid="stCheckbox"] label p { color: var(--ink) !important; }
/* Dropdown menus */
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] { background: var(--card) !important; }
[data-baseweb="popover"] li, [data-baseweb="popover"] [role="option"] { color: var(--ink) !important; background: var(--card) !important; }
[data-baseweb="popover"] [role="option"]:hover, [data-baseweb="popover"] [aria-selected="true"] { background: var(--sage-100) !important; }
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------
# Session state, messages and navigation
# --------------------------------------------------------------------------
def init_state():
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("selected_issue", None)
    st.session_state.setdefault("flash", None)
    st.session_state.setdefault("form_nonce", 0)
    st.session_state.setdefault("delete_confirm", None)


def flash(kind: str, text: str):
    """Queue a message to show after the next rerun."""
    st.session_state.flash = (kind, text)


def show_flash():
    item = st.session_state.pop("flash", None)
    if item:
        kind, text = item
        {"success": st.success, "info": st.info, "warning": st.warning, "error": st.error}.get(kind, st.info)(text)


def flash_reply(text):
    """Show the backend's plain-string reply (e.g. 'Successfully voted!')."""
    flash(api.reply_kind(text), str(text))


def logout(message: str | None = None):
    for key in ("user", "selected_issue", "nav", "delete_confirm", "pending_nav"):
        st.session_state.pop(key, None)
    st.session_state.flash = ("info", message) if message else None
    st.cache_data.clear()


def go_to_issue(uid: int):
    """on_click callback: open an issue on the Issue Detail page."""
    st.session_state.selected_issue = uid
    st.session_state.pending_nav = "Issue Detail"


def go_to(page: str):
    st.session_state.pending_nav = page


def refresh():
    st.cache_data.clear()


def call(fn, *args, **kwargs):
    """Run an API call. On failure show a readable error and return (False, None)."""
    try:
        return True, fn(*args, **kwargs)
    except api.ApiError as exc:
        if exc.is_auth_failure and st.session_state.get("user"):
            logout(f"You were signed out: {exc.message}")
            st.rerun()
        st.error(exc.message)
        return False, None


# Cached reads: avoids calling the backend on every click. Cleared after any change.
@st.cache_data(ttl=20, show_spinner=False)
def _issues(admin: bool):
    return api.fetch_issues(admin)


@st.cache_data(ttl=20, show_spinner=False)
def _issue(uid: int, admin: bool):
    return api.fetch_issue(uid, admin)


@st.cache_data(ttl=20, show_spinner=False)
def _comments(uid: int, admin: bool):
    return api.fetch_comments(uid, admin)


# --------------------------------------------------------------------------
# Reusable UI pieces
# --------------------------------------------------------------------------
def page_header(title: str, subtitle: str = ""):
    st.markdown(
        f"<div class='dj-title'>{esc(title)}</div><div class='dj-subtitle'>{esc(subtitle)}</div>",
        unsafe_allow_html=True,
    )


def metric_cards(items):
    """items: list of (label, value, tone) where tone is sage, ochre or leaf."""
    cells = "".join(
        f"<div class='dj-metric dj-{tone}'><div class='dj-metric-value'>{value}</div>"
        f"<div class='dj-metric-label'>{esc(label)}</div></div>"
        for label, value, tone in items
    )
    st.markdown(f"<div class='dj-metrics'>{cells}</div>", unsafe_allow_html=True)


def empty_state(text: str):
    st.markdown(f"<div class='dj-empty'>{esc(text)}</div>", unsafe_allow_html=True)


def is_admin(user) -> bool:
    return bool(user) and user["role"] == "admin"


def banner_if_banned(user):
    if user["banned"]:
        st.warning("Your account is banned. You can read issues, but you can't post, comment, vote or subscribe. Contact an admin.")


def filter_controls(prefix: str, with_status: bool = True):
    cols = st.columns([3, 1.3, 1.5]) if with_status else st.columns([3, 1.5])
    query = cols[0].text_input("Search", placeholder="Search by title, roll number or #id", key=f"{prefix}_q")
    status = "All"
    if with_status:
        status = cols[1].selectbox("Status", ["All", "Open", "Closed"], key=f"{prefix}_status")
    sort = cols[-1].selectbox("Sort by", ["Newest first", "Oldest first", "Most subscribers"], key=f"{prefix}_sort")
    return query, status, sort


def delete_confirmation(user):
    """Second step of deleting an issue (admin only)."""
    uid = st.session_state.get("delete_confirm")
    if uid is None or not is_admin(user):
        return
    with st.container(border=True):
        st.warning(f"Delete issue #{uid} and all its comments? This can't be undone.")
        c1, c2, _ = st.columns([1, 1, 3])
        if c1.button("Delete issue", type="primary", key="delete_yes"):
            ok, _ = call(api.delete_issue, user["roll"], uid)
            st.session_state.delete_confirm = None
            if ok:
                refresh()
                if st.session_state.get("selected_issue") == uid:
                    st.session_state.selected_issue = None
                    go_to("Manage Issues")
                flash("success", f"Issue #{uid} was deleted.")
                st.rerun()
        if c2.button("Cancel", key="delete_no"):
            st.session_state.delete_confirm = None
            st.rerun()


def render_issue_list(issues, prefix: str, user, admin_tools: bool = False):
    if admin_tools:
        delete_confirmation(user)
    if not issues:
        empty_state("No issues match.")
        return
    for issue in issues:
        uid = issue["uid"]
        status = issue.get("status", "open")
        subs = issue.get("subs_count", 0)
        with st.container(border=True):
            widths = [5, 1.1, 1, 1.1, 1] if admin_tools else [6, 1.2, 1]
            cols = st.columns(widths)
            cols[0].markdown(
                f"<div class='dj-issue-title'>{esc(issue.get('title', '(no title)'))}</div>"
                f"<div class='dj-meta'>Issue #{uid}, by {esc(issue.get('author', 'unknown'))}, "
                f"{subs} subscriber{'s' if subs != 1 else ''}</div>",
                unsafe_allow_html=True,
            )
            cols[1].markdown(status_badge(status), unsafe_allow_html=True)
            cols[2].button("Open", key=f"{prefix}_open_{uid}", on_click=go_to_issue, args=(uid,))
            if admin_tools:
                new_status = "closed" if status == "open" else "open"
                if cols[3].button("Close" if status == "open" else "Reopen", key=f"{prefix}_toggle_{uid}"):
                    ok, reply = call(api.set_issue_status, user["roll"], uid, new_status)
                    if ok:
                        refresh()
                        flash_reply(reply)
                        st.rerun()
                if cols[4].button("Delete", key=f"{prefix}_del_{uid}"):
                    st.session_state.delete_confirm = uid
                    st.rerun()


# --------------------------------------------------------------------------
# Login
# --------------------------------------------------------------------------
def login_page():
    show_flash()
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)
        st.markdown("<div class='dj-login-title'>🏛️ Dorm Judge</div>", unsafe_allow_html=True)
        st.markdown("<div class='dj-subtitle'>Report hostel problems and help get them fixed.</div>", unsafe_allow_html=True)
        with st.form("login_form"):
            roll = st.text_input("Roll number", placeholder="e.g. IC2026001", max_chars=20)
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        st.caption("There are no passwords in Dorm Judge yet. Your roll number is how the system knows who you are. "
                   "New accounts are created by an admin.")
        with st.expander("Can't sign in as an admin?"):
            st.markdown(
                "Admin accounts aren't created in this app. The backend treats a roll number as an admin only if it is "
                "listed in its `admins.json` file, and roll numbers are case-sensitive. "
                "Whoever runs the backend can check or add admins with `python admin_setup.py list` "
                "(see the README)."
            )
        if submitted:
            if not roll.strip():
                st.warning("Enter your roll number to sign in.")
                return
            with st.spinner("Checking…"):
                ok, user = call(api.identify, roll)
            if ok and user is None:
                st.error("That roll number isn't registered. Check the spelling and capitalisation, or ask an admin to add you.")
            elif ok:
                st.session_state.user = user
                st.session_state.flash = None
                st.rerun()


# --------------------------------------------------------------------------
# Student pages
# --------------------------------------------------------------------------
def page_dashboard(user):
    page_header(f"Welcome, {user['roll']}", "Here is what is happening in the hostels.")
    show_flash()
    banner_if_banned(user)
    ok, issues = call(_issues, False)
    if not ok:
        return
    mine = api.summarize([i for i in issues if i.get("author") == user["roll"]])
    everyone = api.summarize(issues)
    st.subheader("Your issues")
    metric_cards([("Posted by you", mine.total, "sage"), ("Open", mine.open, "ochre"), ("Closed", mine.closed, "leaf")])
    st.subheader("All hostels")
    metric_cards([("Total issues", everyone.total, "sage"), ("Open", everyone.open, "ochre"), ("Closed", everyone.closed, "leaf")])
    st.subheader("Open issues people care about most")
    top = api.filter_issues(issues, status="Open", sort="Most subscribers")[:5]
    render_issue_list(top, "dash", user)
    st.button("Report a new issue", type="primary", on_click=go_to, args=("Report an Issue",), key="dash_report")


def page_all_issues(user):
    page_header("All issues", "Every issue reported in the hostels. Open one to read it, comment, or vote on solutions.")
    show_flash()
    ok, issues = call(_issues, False)
    if not ok:
        return
    query, status, sort = filter_controls("all")
    render_issue_list(api.filter_issues(issues, query, status, sort), "all", user)


def page_my_issues(user):
    page_header("My issues", "Issues you have reported.")
    show_flash()
    ok, issues = call(_issues, False)
    if not ok:
        return
    mine = [i for i in issues if i.get("author") == user["roll"]]
    if not mine:
        empty_state("You haven't reported any issues yet.")
        st.button("Report an issue", type="primary", on_click=go_to, args=("Report an Issue",), key="mine_report")
        return
    query, status, sort = filter_controls("mine")
    render_issue_list(api.filter_issues(mine, query, status, sort), "mine", user)


def page_report(user):
    page_header("Report an issue", "Describe the problem so the right people can see it and help.")
    show_flash()
    banner_if_banned(user)
    n = st.session_state.form_nonce
    with st.form(f"report_form_{n}"):
        title = st.text_input("Title", max_chars=api.TITLE_MAX, placeholder="Water cooler broken on 2nd floor", key=f"report_title_{n}")
        body = st.text_area(
            "Description", height=180, key=f"report_body_{n}",
            placeholder="Where is the problem, since when, and what have you already tried?",
        )
        submitted = st.form_submit_button("Post issue", type="primary", disabled=user["banned"])
    if submitted:
        problems = api.validate_issue(title, body)
        if problems:
            for p in problems:
                st.error(p)
            return
        ok, issue = call(api.post_issue, user["roll"], title, body)
        if ok:
            refresh()
            st.session_state.form_nonce += 1
            uid = issue.get("uid") if isinstance(issue, dict) else None
            flash("success", f"Issue #{uid} posted. You're subscribed to it automatically." if uid is not None else "Issue posted.")
            if uid is not None:
                go_to_issue(uid)
            st.rerun()


# --------------------------------------------------------------------------
# Issue detail (shared by students and admins)
# --------------------------------------------------------------------------
def page_issue_detail(user):
    admin = is_admin(user)
    page_header("Issue details")
    show_flash()
    delete_confirmation(user)
    ok, issues = call(_issues, admin)
    if not ok:
        return
    if not issues:
        empty_state("There are no issues yet.")
        return

    titles = {i["uid"]: i.get("title", "") for i in issues}
    uids = sorted(titles, reverse=True)
    selected = st.session_state.get("selected_issue")
    index = uids.index(selected) if selected in uids else 0
    chosen = st.selectbox("Issue", uids, index=index, format_func=lambda u: f"#{u}  {titles[u]}", key=f"picker_{selected}")
    if chosen != selected:
        st.session_state.selected_issue = chosen
        if selected is not None:
            st.rerun()
    uid = chosen

    ok, issue = call(_issue, uid, admin)
    if not ok:
        return
    ok, comments = call(_comments, uid, admin)
    if not ok:
        return

    status = issue.get("status", "open")
    is_open = status == "open"
    with st.container(border=True):
        st.markdown(
            f"<div class='dj-title' style='font-size:1.4rem'>{esc(issue.get('title'))}</div>"
            f"<div class='dj-meta'>Issue #{uid}, reported by {esc(issue.get('author'))}, "
            f"{issue.get('subs_count', 0)} subscriber(s)</div>"
            f"<div style='margin:.6rem 0'>{status_badge(status)}</div>"
            f"<div class='dj-body'>{esc(issue.get('body'))}</div>",
            unsafe_allow_html=True,
        )
        actions = st.columns([1.2, 1.2, 1, 3] if admin else [1.2, 4])
        if actions[0].button("Subscribe", key=f"sub_{uid}", disabled=(user["banned"] or (not admin and not is_open))):
            fn = api.admin_subscribe if admin else api.subscribe
            ok, reply = call(fn, user["roll"], uid)
            if ok:
                refresh()
                flash_reply(reply)
                st.rerun()
        if admin:
            if actions[1].button("Close issue" if is_open else "Reopen issue", key=f"toggle_{uid}"):
                ok, reply = call(api.set_issue_status, user["roll"], uid, "closed" if is_open else "open")
                if ok:
                    refresh()
                    flash_reply(reply)
                    st.rerun()
            if actions[2].button("Delete", key=f"del_{uid}"):
                st.session_state.delete_confirm = uid
                st.rerun()

    shown = [c for c in comments if not (c.get("comment_no") == 1 and c.get("roll") == issue.get("author") and c.get("body") == issue.get("body"))]
    st.subheader(f"Comments ({len(shown)})")
    if not is_open:
        st.info("This issue is closed. Comments and votes are paused" + (" until an admin reopens it." if not admin else ". Reopen it to continue the discussion."))
    for c in comments:
        # The backend copies the issue text into comment #1 when an issue is posted; don't show it twice.
        if c.get("comment_no") == 1 and c.get("roll") == issue.get("author") and c.get("body") == issue.get("body"):
            continue
        render_comment(c, uid, user, admin, is_open)

    if is_open:
        render_comment_form(uid, user, admin)


def render_comment(c, uid, user, admin, is_open):
    no = c.get("comment_no")
    roll = c.get("roll", "unknown")
    is_solution = bool(c.get("solution"))
    with st.container(border=True):
        head = f"<span class='dj-comment-head'>{esc(roll)}{' (you)' if roll == user['roll'] else ''}</span> "
        if is_solution:
            head += f"<span class='dj-badge dj-badge-blue'>Proposed solution</span> <span class='dj-meta'>{c.get('votes_count', 0)} vote(s)</span>"
        st.markdown(head + f"<div class='dj-body'>{esc(c.get('body'))}</div>", unsafe_allow_html=True)
        if is_solution and not admin:
            b1, b2, _ = st.columns([1, 1.3, 4])
            disabled = user["banned"] or not is_open
            for col, label, fn in ((b1, "Vote", api.vote), (b2, "Remove vote", api.unvote)):
                if col.button(label, key=f"{label}_{uid}_{no}", disabled=disabled):
                    ok, reply = call(fn, user["roll"], uid, no)
                    if ok:
                        refresh()
                        flash_reply(reply)
                        st.rerun()


def render_comment_form(uid, user, admin):
    n = st.session_state.form_nonce
    st.subheader("Add to the discussion")
    if user["banned"]:
        st.warning("You're banned, so you can't comment.")
    with st.form(f"comment_form_{uid}_{n}"):
        body = st.text_area("Your comment", height=120, key=f"comment_body_{uid}_{n}", placeholder="Share an update or suggest a fix.")
        solution = st.checkbox("This is a proposed solution (others can vote on it)", key=f"comment_sol_{uid}_{n}")
        submitted = st.form_submit_button("Post comment", type="primary", disabled=user["banned"])
    if submitted:
        problems = api.validate_comment(body)
        if problems:
            st.error(problems[0])
            return
        fn = api.admin_post_comment if admin else api.post_comment
        ok, _ = call(fn, user["roll"], uid, body, solution)
        if ok:
            refresh()
            st.session_state.form_nonce += 1
            flash("success", "Comment posted.")
            st.rerun()


# --------------------------------------------------------------------------
# Admin pages
# --------------------------------------------------------------------------
def page_overview(user):
    if not is_admin(user):
        st.error("This page is for admins.")
        return
    page_header(f"Admin overview", f"Signed in as {user['roll']}. Open issues are listed first so you can act on them quickly.")
    show_flash()
    ok, issues = call(_issues, True)
    if not ok:
        return
    c = api.summarize(issues)
    metric_cards([("Total issues", c.total, "sage"), ("Open", c.open, "ochre"), ("Closed", c.closed, "leaf")])
    st.subheader("Open issues")
    open_issues = api.filter_issues(issues, status="Open", sort="Most subscribers")
    if not open_issues:
        empty_state("Nothing is open right now.")
    else:
        render_issue_list(open_issues[:10], "ov", user, admin_tools=True)
        if len(open_issues) > 10:
            st.caption(f"Showing 10 of {len(open_issues)} open issues. Use Manage Issues to see them all.")


def page_manage(user):
    if not is_admin(user):
        st.error("This page is for admins.")
        return
    page_header("Manage issues", "Search, close, reopen or delete issues.")
    show_flash()
    ok, issues = call(_issues, True)
    if not ok:
        return
    query, status, sort = filter_controls("manage")
    render_issue_list(api.filter_issues(issues, query, status, sort), "mg", user, admin_tools=True)


def page_users(user):
    if not is_admin(user):
        st.error("This page is for admins.")
        return
    page_header("Users", "Add accounts and ban or unban students. The backend has no user list, so you enter roll numbers directly.")
    show_flash()
    n = st.session_state.form_nonce
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader("Create a user")
        with st.form(f"create_user_{n}"):
            role = st.radio("Role", ["Student", "Admin"], horizontal=True)
            new_roll = st.text_input("Roll number", key=f"nu_roll_{n}", placeholder="IC2026100")
            name = st.text_input("Name (admins only)", key=f"nu_name_{n}")
            submitted = st.form_submit_button("Create user", type="primary")
        if submitted:
            problems = api.validate_new_user(new_roll, role, name)
            if problems:
                for p in problems:
                    st.error(p)
            else:
                ok, res = call(api.create_user, user["roll"], new_roll.strip(), role, name)
                if ok:
                    st.session_state.form_nonce += 1
                    shown = res.get("created", new_roll) if isinstance(res, dict) else new_roll
                    flash("success", f"Created {role.lower()} account for {shown}.")
                    st.rerun()
    with right, st.container(border=True):
        st.subheader("Ban or unban a student")
        with st.form(f"ban_form_{n}"):
            target = st.text_input("Student roll number", key=f"ban_roll_{n}", placeholder="IC2026001")
            action = st.radio("Action", ["Ban", "Unban"], horizontal=True)
            submitted = st.form_submit_button("Apply", type="primary")
        if submitted:
            if len(target.strip()) != api.STUDENT_ROLL_LENGTH:
                st.error(f"A student roll number is exactly {api.STUDENT_ROLL_LENGTH} characters.")
            else:
                ok, reply = call(api.set_ban, user["roll"], target.strip(), action == "Ban")
                if ok:
                    st.session_state.form_nonce += 1
                    flash_reply(reply)
                    st.rerun()


# --------------------------------------------------------------------------
# App shell
# --------------------------------------------------------------------------
STUDENT_PAGES = {
    "Dashboard": page_dashboard,
    "All Issues": page_all_issues,
    "My Issues": page_my_issues,
    "Report an Issue": page_report,
    "Issue Detail": page_issue_detail,
}
ADMIN_PAGES = {
    "Overview": page_overview,
    "Manage Issues": page_manage,
    "Issue Detail": page_issue_detail,
    "Users": page_users,
}
ICONS = {
    "Dashboard": "🏠", "All Issues": "📋", "My Issues": "🙋", "Report an Issue": "✏️", "Issue Detail": "💬",
    "Overview": "📊", "Manage Issues": "🛠️", "Users": "👥",
}


def main():
    init_state()
    user = st.session_state.user
    if not user:
        login_page()
        return

    pages = ADMIN_PAGES if is_admin(user) else STUDENT_PAGES
    pending = st.session_state.pop("pending_nav", None)
    if pending in pages:
        st.session_state.nav = pending
    if st.session_state.get("nav") not in pages:
        st.session_state.nav = next(iter(pages))

    with st.sidebar:
        st.markdown("<div class='dj-brand'>🏛️ Dorm Judge</div><div class='dj-brand-sub'>IIIT Bangalore hostels</div>", unsafe_allow_html=True)
        role_label = "Admin" if is_admin(user) else "Student"
        st.markdown(f"<div class='dj-user'>Signed in as<br><b>{esc(user['roll'])}</b> ({role_label})</div>", unsafe_allow_html=True)
        st.radio("Navigation", list(pages), key="nav", format_func=lambda p: f"{ICONS.get(p, '')}  {p}", label_visibility="collapsed")
        st.divider()
        st.button("Refresh data", on_click=refresh, key="refresh")
        if st.button("Sign out", key="signout"):
            logout("You've been signed out.")
            st.rerun()

    pages[st.session_state.nav](user)


main()