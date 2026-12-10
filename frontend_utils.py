"""Dorm Judge: API layer and helpers.

Every request to the FastAPI backend goes through `_request()` below.
This file does not import Streamlit, so it can be tested on its own.

Backend facts this file is built on (all taken from API.py):
  * There is no login, token or cookie. A user is identified only by the
    roll number sent with each request.
  * Issues only have the status "open" or "closed".
  * Admin routes live under /admin/..., plus a few admin-only routes that
    take the caller's roll number as a query parameter.
"""
from __future__ import annotations

import html
import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT_SECONDS = float(os.getenv("API_TIMEOUT", "8"))

# Mirrors the limits in the backend's Pydantic models.
TITLE_MIN, TITLE_MAX = 3, 100
BODY_MIN = 5
STUDENT_ROLL_LENGTH = 9


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------
class ApiError(Exception):
    """Anything that goes wrong while talking to the backend.

    kind is "network" (backend unreachable), "http" (backend replied with an
    error status) or "parse" (reply was not the JSON we expected).
    """

    def __init__(self, message: str, status: int | None = None, kind: str = "http"):
        super().__init__(message)
        self.message = message
        self.status = status
        self.kind = kind

    @property
    def is_auth_failure(self) -> bool:
        """True when the backend says our user no longer exists or isn't an admin."""
        text = self.message.lower()
        return self.kind == "http" and self.status in (403, 404) and (
            "user not found" in text
            or "user does not exist" in text
            or "not admin" in text
        )


def _error_detail(resp: requests.Response) -> str:
    """Pull a readable message out of a FastAPI error response."""
    try:
        data = resp.json()
    except ValueError:
        return (resp.text or "").strip()[:200] or f"Request failed ({resp.status_code})."
    detail = data.get("detail") if isinstance(data, dict) else None
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list):  # Pydantic validation errors (HTTP 422)
        parts = []
        for item in detail:
            if isinstance(item, dict):
                where = ".".join(str(p) for p in item.get("loc", []) if p not in ("body", "query", "path"))
                msg = item.get("msg", "invalid value")
                parts.append(f"{where}: {msg}" if where else msg)
        return "; ".join(parts) or "The backend rejected the request."
    return f"Request failed ({resp.status_code})."


def _request(method: str, path: str, *, params: dict | None = None, json: dict | None = None) -> Any:
    """Single place where HTTP happens. Returns parsed JSON, or None for 204."""
    url = f"{API_BASE_URL}{path}"
    try:
        resp = requests.request(method, url, params=params, json=json, timeout=TIMEOUT_SECONDS)
    except requests.exceptions.ConnectionError:
        raise ApiError(
            f"Can't reach the Dorm Judge backend at {API_BASE_URL}. "
            "Check that it is running, then try again.",
            kind="network",
        ) from None
    except requests.exceptions.Timeout:
        raise ApiError("The backend took too long to respond. Try again in a moment.", kind="network") from None
    except requests.exceptions.RequestException as exc:
        raise ApiError(f"Network problem ({exc.__class__.__name__}). Try again.", kind="network") from None

    if resp.status_code >= 400:
        raise ApiError(_error_detail(resp), status=resp.status_code)
    if resp.status_code == 204 or not resp.content:
        return None
    try:
        return resp.json()
    except ValueError:
        raise ApiError("The backend sent a reply this app couldn't read.", status=resp.status_code, kind="parse") from None


def _path_part(value: str | int) -> str:
    return quote(str(value), safe="")


# --------------------------------------------------------------------------
# Identifying a user (the backend has no login endpoint)
# --------------------------------------------------------------------------
def _unexpected(exc: "ApiError | None" = None) -> ApiError:
    """Error for a sign-in probe reply we don't recognise. Includes the backend's own words
    so a changed error message in API.py is easy to spot."""
    if exc is None:
        return ApiError("Sign-in check failed: the backend accepted a request it should have rejected. "
                        "Has API.py changed? See identify() in frontend_utils.py.")
    return ApiError(f"Sign-in check failed: the backend replied {exc.status} \"{exc.message}\", which this app "
                    "doesn't recognise. Has API.py changed? See identify() in frontend_utils.py.", exc.status)


def identify(roll: str) -> dict | None:
    """Work out whether a roll number is an admin, a student, or unknown.

    Uses two harmless probes that target issue -1, which can never exist:
      1. DELETE /delete_issue/-1?roll=<roll>
           404 "Issue does not exist" -> admin
           403 "User is not admin"    -> a student
           404 "User does not exist"  -> unknown roll
      2. (students only) PATCH /vote/<roll>/-1/0
           403 (banned)               -> banned student
           404 "Issue Does not exist" -> student in good standing

    This depends on the backend's current error messages. If the team
    adds a real login endpoint, replace this function.
    Returns {"roll", "role", "banned"} or None when the roll is unknown.
    """
    roll = roll.strip()

    try:
        _request("DELETE", "/delete_issue/-1", params={"roll": roll})
    except ApiError as exc:
        if exc.kind != "http":
            raise
        text = exc.message.lower()
        if exc.status == 404 and "issue does not exist" in text:
            return {"roll": roll, "role": "admin", "banned": False}
        if exc.status == 404 and "user does not exist" in text:
            return None
        if not (exc.status == 403 and "not admin" in text):
            raise _unexpected(exc) from None
    else:
        raise _unexpected()

    # It's a student. Check for a ban.
    try:
        _request("PATCH", f"/vote/{_path_part(roll)}/-1/0")
    except ApiError as exc:
        if exc.kind != "http":
            raise
        text = exc.message.lower()
        if exc.status == 403 and "banned" in text:
            return {"roll": roll, "role": "student", "banned": True}
        if exc.status == 404 and "user does not exist" in text:
            return None
        if exc.status == 404 and "issue does not exist" in text:
            return {"roll": roll, "role": "student", "banned": False}
        raise _unexpected(exc) from None
    raise _unexpected()


# --------------------------------------------------------------------------
# Reading issues and comments
# --------------------------------------------------------------------------
def _prefix(admin: bool) -> str:
    return "/admin" if admin else ""


def fetch_issues(admin: bool = False) -> list[dict]:
    """GET /view_issues  or  GET /admin/view_issues"""
    data = _request("GET", f"{_prefix(admin)}/view_issues")
    if not isinstance(data, list):
        raise ApiError("The issue list came back in an unexpected format.", kind="parse")
    return [i for i in data if isinstance(i, dict) and isinstance(i.get("uid"), int)]


def fetch_issue(uid: int, admin: bool = False) -> dict:
    """GET /view_issues/{uid}  or  GET /admin/view_issues/{uid}"""
    data = _request("GET", f"{_prefix(admin)}/view_issues/{int(uid)}")
    if not isinstance(data, dict):
        raise ApiError("The issue came back in an unexpected format.", kind="parse")
    return data


def fetch_comments(uid: int, admin: bool = False) -> list[dict]:
    """GET /view_comments/{uid}  or  GET /admin/view_comments/{uid}"""
    data = _request("GET", f"{_prefix(admin)}/view_comments/{int(uid)}")
    if not isinstance(data, list):
        raise ApiError("The comments came back in an unexpected format.", kind="parse")
    comments = [c for c in data if isinstance(c, dict)]
    return sorted(comments, key=lambda c: c.get("comment_no", 0))


# --------------------------------------------------------------------------
# Student actions
# --------------------------------------------------------------------------
def post_issue(roll: str, title: str, body: str) -> dict:
    """POST /post_issue  (body: title, roll, body)"""
    return _request("POST", "/post_issue", json={"title": title.strip(), "roll": roll, "body": body.strip()})


def post_comment(roll: str, uid: int, body: str, solution: bool) -> dict:
    """POST /post_comment  (body: roll, uid, solution, body)"""
    return _request(
        "POST", "/post_comment",
        json={"roll": roll, "uid": int(uid), "solution": bool(solution), "body": body.strip()},
    )


def subscribe(roll: str, uid: int) -> str:
    """PATCH /subscribe?roll=&uid="""
    return _request("PATCH", "/subscribe", params={"roll": roll, "uid": int(uid)})


def vote(roll: str, uid: int, comment_no: int) -> str:
    """PATCH /vote/{roll}/{issue_uid}/{comment_no}"""
    return _request("PATCH", f"/vote/{_path_part(roll)}/{int(uid)}/{int(comment_no)}")


def unvote(roll: str, uid: int, comment_no: int) -> str:
    """PATCH /unvote/{roll}/{issue_uid}/{comment_no}"""
    return _request("PATCH", f"/unvote/{_path_part(roll)}/{int(uid)}/{int(comment_no)}")


# --------------------------------------------------------------------------
# Admin actions
# --------------------------------------------------------------------------
def admin_post_comment(roll: str, uid: int, body: str, solution: bool) -> dict:
    """POST /admin/post_comment  (body: roll, uid, solution, body)"""
    return _request(
        "POST", "/admin/post_comment",
        json={"roll": roll, "uid": int(uid), "solution": bool(solution), "body": body.strip()},
    )


def admin_subscribe(roll: str, uid: int) -> str:
    """PATCH /admin/subscribe?roll=&uid="""
    return _request("PATCH", "/admin/subscribe", params={"roll": roll, "uid": int(uid)})


def set_issue_status(roll: str, uid: int, status: str) -> str:
    """PATCH /set_issue_status/{uid}?roll=&status=open|closed"""
    return _request("PATCH", f"/set_issue_status/{int(uid)}", params={"roll": roll, "status": status})


def delete_issue(roll: str, uid: int) -> None:
    """DELETE /delete_issue/{uid}?roll=   (backend replies 204 No Content)"""
    _request("DELETE", f"/delete_issue/{int(uid)}", params={"roll": roll})


def set_ban(roll: str, student_roll: str, banned: bool) -> str:
    """PATCH /set_ban/{student_roll}?roll=&banned=true|false"""
    return _request(
        "PATCH", f"/set_ban/{_path_part(student_roll)}",
        params={"roll": roll, "banned": "true" if banned else "false"},
    )


def create_user(calling_roll: str, new_roll: str, role: str, name: str = "") -> dict:
    """POST /create_user  (body: calling_user_roll, roll, role, name)"""
    payload = {"calling_user_roll": calling_roll, "roll": new_roll, "role": role}
    if role == "Admin":
        payload["name"] = name.strip()
    return _request("POST", "/create_user", json=payload)


# --------------------------------------------------------------------------
# Validation (mirrors backend rules so users get quick feedback;
# the backend still has the final say)
# --------------------------------------------------------------------------
def validate_issue(title: str, body: str) -> list[str]:
    problems = []
    t, b = title.strip(), body.strip()
    if len(t) < TITLE_MIN:
        problems.append(f"Title needs at least {TITLE_MIN} characters.")
    if len(t) > TITLE_MAX:
        problems.append(f"Title can be at most {TITLE_MAX} characters.")
    if len(b) < BODY_MIN:
        problems.append(f"Description needs at least {BODY_MIN} characters.")
    return problems


def validate_comment(body: str) -> list[str]:
    if len(body.strip()) < BODY_MIN:
        return [f"Comment needs at least {BODY_MIN} characters."]
    return []


def validate_new_user(roll: str, role: str, name: str) -> list[str]:
    roll = roll.strip()
    problems = []
    if role == "Student" and len(roll) != STUDENT_ROLL_LENGTH:
        problems.append(f"A student roll number must be exactly {STUDENT_ROLL_LENGTH} characters.")
    if role == "Admin":
        if not roll:
            problems.append("Enter a roll number for the admin.")
        if not name.strip():
            problems.append("Enter the admin's name.")
    return problems


# --------------------------------------------------------------------------
# Display helpers
# --------------------------------------------------------------------------
@dataclass
class Counts:
    total: int
    open: int
    closed: int


def summarize(issues: list[dict]) -> Counts:
    n_open = sum(1 for i in issues if i.get("status") == "open")
    n_closed = sum(1 for i in issues if i.get("status") == "closed")
    return Counts(total=len(issues), open=n_open, closed=n_closed)


def filter_issues(issues: list[dict], query: str = "", status: str = "All", sort: str = "Newest first") -> list[dict]:
    q = query.strip().lower()
    result = []
    for i in issues:
        if status != "All" and i.get("status") != status.lower():
            continue
        if q:
            haystack = f"{i.get('title', '')} {i.get('author', '')} #{i.get('uid')}".lower()
            if q not in haystack:
                continue
        result.append(i)
    if sort == "Most subscribers":
        result.sort(key=lambda i: (-i.get("subs_count", 0), -i["uid"]))
    elif sort == "Oldest first":
        result.sort(key=lambda i: i["uid"])
    else:
        result.sort(key=lambda i: -i["uid"])
    return result


def esc(value: Any) -> str:
    """Escape text before putting it inside HTML (issue text is user-written)."""
    return html.escape("" if value is None else str(value))


def status_badge(status: str) -> str:
    tone = {"open": "amber", "closed": "green"}.get(status, "slate")
    return f"<span class='dj-badge dj-badge-{tone}'>{esc(str(status).capitalize())}</span>"


def reply_kind(text: Any) -> str:
    """The backend answers some PATCH calls with a plain string.
    Decide whether that string reports a change ("success") or a no-op ("info")."""
    t = str(text).lower()
    if t.startswith("successfully") or " is now " in t:
        return "success"
    return "info"