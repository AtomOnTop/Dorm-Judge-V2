import sys
import requests

BASE = "http://127.0.0.1:8000"
passed = 0
failed = 0


def check(name, response, expected_status, test=None):
    """PASS if status code matches expected_status and optional body test returns True."""
    global passed, failed
    ok = response.status_code == expected_status
    if ok and test is not None:
        try:
            ok = bool(test(response.json()))
        except Exception:
            ok = False

    if ok:
        passed += 1
        print(f"PASS: {name}")
    else:
        failed += 1
        print(
            f"FAIL: {name} (got {response.status_code}, expected {expected_status}) "
            f"{response.text[:120]}"
        )


# 1-5: Initial reads & 404s
check(
    "01. list initial issues: 1 starter issue",
    requests.get(f"{BASE}/view_issues"),
    200,
    lambda d: len(d) == 1 and d[0]["uid"] == 0 and d[0]["subs_count"] == 1,
)
check(
    "02. view issue 0 details",
    requests.get(f"{BASE}/view_issues/0"),
    200,
    lambda d: d["uid"] == 0 and d["author"] == "IC2026006" and d["status"] == "open",
)
check(
    "03. view nonexistent issue 999",
    requests.get(f"{BASE}/view_issues/999"),
    404,
)
check(
    "04. view initial comments on issue 0",
    requests.get(f"{BASE}/view_comments/0"),
    200,
    lambda d: len(d) == 1 and d[0]["comment_no"] == 1 and d[0]["solution"] is False,
)
check(
    "05. view comments on nonexistent issue 999",
    requests.get(f"{BASE}/view_comments/999"),
    404,
)

# 6-10: Posting issues & validation
NEW_ISSUE = {
    "title": "Water cooler leak",
    "roll": "IC2026001",
    "body": "Second floor water cooler is leaking onto the floor.",
}
check(
    "06. post valid issue as IC2026001",
    requests.post(f"{BASE}/post_issue", json=NEW_ISSUE),
    201,
    lambda d: d["uid"] == 1 and d["author"] == "IC2026001" and d["subs"] == ["IC2026001"],
)
check(
    "07. list issues after creating uid 1: count is 2",
    requests.get(f"{BASE}/view_issues"),
    200,
    lambda d: len(d) == 2 and d[1]["uid"] == 1,
)
check(
    "08. post issue with unknown student roll",
    requests.post(
        f"{BASE}/post_issue",
        json={"title": "Test issue", "roll": "IC2026999", "body": "Valid body text"},
    ),
    404,
)
check(
    "09. post issue with invalid fields (short title / bad roll length)",
    requests.post(
        f"{BASE}/post_issue",
        json={"title": "No", "roll": "SHORT", "body": "Valid body"},
    ),
    422,
)
check(
    "10. verify issue 1 has 1 subscriber after creation",
    requests.get(f"{BASE}/view_issues/1"),
    200,
    lambda d: d["subs_count"] == 1,
)

# 11-15: Comments & validation
check(
    "11. post normal comment on issue 1",
    requests.post(
        f"{BASE}/post_comment",
        json={"roll": "IC2026001", "uid": 1, "solution": False, "body": "Checking the valve now."},
    ),
    201,
    lambda d: d["comment_no"] == 2 and d["solution"] is False,
)
check(
    "12. post solution comment on issue 1",
    requests.post(
        f"{BASE}/post_comment",
        json={"roll": "IC2026006", "uid": 1, "solution": True, "body": "Tightened the inlet nut."},
    ),
    201,
    lambda d: d["comment_no"] == 3 and d["solution"] is True,
)
check(
    "13. view comments on issue 1: solution has votes_count 0",
    requests.get(f"{BASE}/view_comments/1"),
    200,
    lambda d: len(d) == 3 and d[2]["comment_no"] == 3 and d[2]["votes_count"] == 0,
)
check(
    "14. post comment on nonexistent issue 999",
    requests.post(
        f"{BASE}/post_comment",
        json={"roll": "IC2026001", "uid": 999, "solution": False, "body": "Missing issue test."},
    ),
    404,
)
check(
    "15. post comment with too-short body",
    requests.post(
        f"{BASE}/post_comment",
        json={"roll": "IC2026001", "uid": 1, "solution": False, "body": "Hi"},
    ),
    422,
)

# 16-20: Voting & unvoting
check(
    "16. vote on solution comment 3 of issue 1",
    requests.patch(f"{BASE}/vote/IC2026001/1/3"),
    200,
    lambda d: d == "Successfully Voted!",
)
check(
    "17. verify solution comment 3 votes_count is 1",
    requests.get(f"{BASE}/view_comments/1"),
    200,
    lambda d: d[2]["votes_count"] == 1,
)
check(
    "18. vote on non-solution comment 2 -> 422",
    requests.patch(f"{BASE}/vote/IC2026001/1/2"),
    422,
)
check(
    "19. unvote solution comment 3 -> 200 and votes_count back to 0",
    requests.patch(f"{BASE}/unvote/IC2026001/1/3"),
    200,
    lambda d: d == "Successfully unvoted!"
    and requests.get(f"{BASE}/view_comments/1").json()[2]["votes_count"] == 0,
)
check(
    "20. vote on nonexistent issue 999 -> 404",
    requests.patch(f"{BASE}/vote/IC2026001/999/1"),
    404,
)

# 21-24: Subscribe
check(
    "21. subscribe IC2026001 to issue 0",
    requests.patch(f"{BASE}/subscribe", params={"roll": "IC2026001", "uid": 0}),
    200,
    lambda d: "Successfully subscribed" in str(d),
)
check(
    "22. verify issue 0 subs_count increased to 2",
    requests.get(f"{BASE}/view_issues/0"),
    200,
    lambda d: d["subs_count"] == 2,
)
check(
    "23. subscribe with nonexistent student -> 404",
    requests.patch(f"{BASE}/subscribe", params={"roll": "IC2026999", "uid": 0}),
    404,
)
check(
    "24. subscribe with missing parameters -> 401",
    requests.patch(f"{BASE}/subscribe"),
    401,
)

# 25-32: Admin permissions, ban, close issue conflict, delete
check(
    "25. student calling create_user -> 403",
    requests.post(
        f"{BASE}/create_user",
        json={
            "calling_user_roll": "IC2026001",
            "roll": "IC2026088",
            "role": "Student",
            "name": "Test",
        },
    ),
    403,
)
check(
    "26. admin creating new student IC2026099 -> 201",
    requests.post(
        f"{BASE}/create_user",
        json={
            "calling_user_roll": "EXT001",
            "roll": "IC2026099",
            "role": "Student",
            "name": "New Student",
        },
    ),
    201,
    lambda d: d == {"created": "IC2026099", "role": "Student"},
)
check(
    "27. admin creating duplicate roll IC2026001 -> 409",
    requests.post(
        f"{BASE}/create_user",
        json={
            "calling_user_roll": "EXT001",
            "roll": "IC2026001",
            "role": "Student",
            "name": "Dup",
        },
    ),
    409,
)
check(
    "28. admin bans student IC2026099 -> 200",
    requests.patch(
        f"{BASE}/set_ban/IC2026099",
        params={"roll": "EXT001", "banned": True},
    ),
    200,
    lambda d: "banned" in str(d),
)
check(
    "29. banned student IC2026099 tries to post issue -> 403",
    requests.post(
        f"{BASE}/post_issue",
        json={"title": "Banned test", "roll": "IC2026099", "body": "Should be blocked."},
    ),
    403,
)
check(
    "30. admin closes issue 1 -> 200, then commenting on closed issue 1 -> 409",
    requests.patch(f"{BASE}/set_issue_status/1", params={"roll": "EXT001", "status": "closed"}),
    200,
    lambda d: "closed" in str(d)
    and requests.post(
        f"{BASE}/post_comment",
        json={"roll": "IC2026001", "uid": 1, "solution": False, "body": "Closed issue test."},
    ).status_code
    == 409,
)
check(
    "31a. admin views issues without roll -> 401",
    requests.get(f"{BASE}/admin/view_issues"),
    401,
)
check(
    "31b. admin views issues with roll=EXT001 and sees issue 1 closed",
    requests.get(f"{BASE}/admin/view_issues", params={"roll": "EXT001"}),
    200,
    lambda d: any(item["uid"] == 1 and item["status"] == "closed" for item in d),
)
check(
    "32a. admin deletes issue 1 -> 204",
    requests.delete(f"{BASE}/delete_issue/1", params={"roll": "EXT001"}),
    204,
)
check(
    "32b. deleted issue 1 returns 404 on GET",
    requests.get(f"{BASE}/view_issues/1"),
    404,
)

print(f"\nPassed: {passed} | Failed: {failed}")
sys.exit(1 if failed > 0 else 0)
