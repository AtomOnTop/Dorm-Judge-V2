# Dorm-Judge

Dorm-Judge is a REST API, built with **FastAPI** (Python), that lets students of IIIT-B raise issues about their hostels and suggest solutions in a systematic, organised way. 

Students can discuss an issue in its comment thread, mark comments as proposed solutions, and vote on the solutions they like best. 

Admins can moderate: close, reopen or delete issues, ban or unban students, and add new users.

---

## Table of Contents

1. [Features](#features)
2. [Roles and Permissions](#roles-and-permissions)
3. [Getting Started](#getting-started)
4. [Interactive API Docs](#interactive-api-docs)
5. [Class Models](#class-models)
6. [API Reference](#api-reference)
7. [Data Storage](#data-storage)
8. [Rules](#rules)
9. [Error Codes](#error-codes)
10. [Example Usage](#example-usage)
11. [Project Structure](#project-structure)

---

## Features

- Post hostel issues with a title and description
- Comment on issues, and flag a comment as a **solution**
- Vote and unvote on solutions
- Subscribe to issues you care about
- View all issues, a single issue, or the full comment thread of an issue
- Admin moderation: close, reopen and delete issues; ban and unban students; create new students and admins
- Automatic creation of the JSON data files, seeded with sample data, on first run

---

## Roles and Permissions

**STUDENT**
Every student has the option to:
1) Post *an issue* (`POST` request)
2) Post a *comment or solution to an existing issue* (`POST` request)
3) Subscribe to an issue (`PATCH` request)
4) Vote or unvote on a *solution* (`PATCH` request)
5) View issues (`GET` request)
6) View comments of an issue (`GET` request)

**ADMIN**
An admin has the option to:
1) Post a *comment or solution to an existing issue* (`POST` request)
2) Create a new user (`POST` request)
3) Delete an issue (`DELETE` request)
4) Close or reopen an existing issue (`PATCH` request)
5) Ban or unban a user (`PATCH` request)
6) Subscribe to an issue (`PATCH` request)
7) View issues (`GET` request)
8) View comments of an issue (`GET` request)

Banned students can still view issues and comments, but cannot post, comment, subscribe or vote.

---
## Getting Started

### 1. Clone the repository

bash

```bash
git clone <your-repo-url>
cd Dorm-Judge
```

### 2. (Optional) Create a virtual environment

bash

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
Dont use windows
```

### 3. Install dependencies

bash

```bash
pip install fastapi uvicorn
```

### 4. Run the server

bash

```bash
uvicorn API:app --reload
```

The API is now available at `http://127.0.0.1:8000`.

On the first request that touches a data file, the corresponding JSON file (`students.json`, `admins.json`, `issues.json`, `comments.json`) is created next to `API.py` and filled with sample data.

---

## Interactive API Docs

FastAPI generates documentation automatically. With the server running, open:

- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

Endpoints are grouped under the `student` and `admin` tags, and you can try every request directly from the browser.

---
# Class Models

All four models are Pydantic `BaseModel` classes used to validate request bodies.

|#|Class|Used by endpoint|Role|
|---|---|---|---|
|1|`Issue_Post`|`POST /post_issue`|Student|
|2|`Comment_Post`|`POST /post_comment`|Student|
|3|`Admin_Comment_Post`|`POST /admin/post_comment`|Admin|
|4|`User_Create`|`POST /create_user`|Admin|

---

## 1. `Issue_Post`

Request body for posting a new issue.

|Field|Type|Constraints|Default|Example|
|---|---|---|---|---|
|`title`|`str`|min length 3, max length 100|required|`"Flush not working"`|
|`roll`|`str`|min length 9, max length 9|required|n/a|
|`body`|`str`|min length 5|required|`"Sir the flush is not working, please look into it"`|

---

## 2. `Comment_Post`

Request body for a student posting a comment or solution on an existing issue.

|Field|Type|Constraints|Default|Example|
|---|---|---|---|---|
|`roll`|`str`|min length 9, max length 9|required|n/a|
|`uid`|`int`|none|required|`0`|
|`solution`|`bool`|none|`False`|`False`|
|`body`|`str`|min length 5|required|n/a|

Field descriptions:

- `uid`: UID of the issue you want to comment on
- `solution`: Is your comment a solution to this problem?
- `body`: Enter your comment here

---

## 3. `Admin_Comment_Post`

Request body for an admin posting a comment or solution on an existing issue.

|Field|Type|Constraints|Default|Example|
|---|---|---|---|---|
|`roll`|`str`|none|`"EXT001"`|n/a|
|`uid`|`int`|none|required|`0`|
|`solution`|`bool`|none|`False`|`False`|
|`body`|`str`|min length 5|required|n/a|

Field descriptions:

- `roll`: Enter Admin Roll No.
- `uid`: UID of the issue you want to comment on
- `solution`: Is your comment a solution to this problem?
- `body`: Enter your comment here

---

## 4. `User_Create`

Request body for an admin creating a new student or admin account.

|Field|Type|Constraints|Default|Example|
|---|---|---|---|---|
|`calling_user_roll`|`str`|none|`"000"`|n/a|
|`roll`|`str`|none|`"IC2026006"`|n/a|
|`role`|`Literal["Admin", "Student"]`|must be `"Admin"` or `"Student"`|required|n/a|
|`name`|`str`|none|`"Jason"`|n/a|

Field descriptions:

- `calling_user_roll`: Enter your roll number
- `roll`: Enter the roll number
- `name`: Enter name of user (only required for admin)

---
## Differences between the comment models

`Comment_Post` and `Admin_Comment_Post` are almost identical. The only difference is `roll`:

||`Comment_Post`|`Admin_Comment_Post`|
|---|---|---|
|`roll` length|exactly 9 characters|no length limit|
|`roll` default|none (required)|`"EXT001"`|

---
## API Reference

### Student Endpoints

#### `POST /post_issue`: Post a new issue

Request body:

| Field | Type | Rules | Description |
|-------|------|-------|-------------|
| `title` | string | 3 to 100 characters | Short title of the issue |
| `roll` | string | exactly 9 characters | Roll number of the poster |
| `body` | string | at least 5 characters | Description of the issue |

- Returns `201` with the created issue.
- The new issue starts as `open`, and the author is automatically subscribed to it.
- The issue body is also stored as comment number 1 of the issue.

#### `POST /post_comment`: Comment on an issue

Request body:

| Field | Type | Rules | Description |
|-------|------|-------|-------------|
| `roll` | string | exactly 9 characters | Roll number of the commenter |
| `uid` | integer | must be an existing issue | Issue to comment on |
| `solution` | boolean | default `false` | Set `true` to mark the comment as a proposed solution |
| `body` | string | at least 5 characters | The comment text |

- Returns `201` with the created comment.
- Only works on **open** issues.

#### `PATCH /subscribe`: Subscribe to an issue

Query parameters: `roll` (your roll number), `uid` (issue UID).

- Adds the issue to the student's `subscribed_to` list and the student to the issue's `subs` list.
- Subscribing twice returns `"user already subscribed"`.
- Only works on **open** issues.

#### `PATCH /vote/{roll_no}/{issue_uid}/{comment_uid}`: Vote on a solution

Path parameters: the voter's roll number, the issue UID, and the `comment_no` of the comment.

- Only comments marked as `solution` can be voted on.
- A student can vote once per comment; repeating returns `"User Already Voted!"`.
- Only works on **open** issues.

#### `PATCH /unvote/{roll_no}/{issue_uid}/{comment_uid}`: Remove a vote

Same path parameters as `/vote`.

- Removes the student's vote from a solution comment.
- If the student never voted, returns `"User not voted at all!"`.

#### `GET /view_issues`: List all issues

Returns a list of issues, each with `uid`, `author`, `title`, `status` and `subs_count`.

#### `GET /view_issues/{uid}`: View one issue

Returns `uid`, `author`, `title`, `body`, `status` and `subs_count` for the given issue.

#### `GET /view_comments/{uid}`: View comments of an issue

Returns all comments of the issue, each with `comment_no`, `roll`, `body` and `solution`. Solution comments additionally include `votes_count`.

---

### Admin Endpoints

Admin endpoints require the caller's roll number to belong to an admin. Students receive `403`, and unknown roll numbers receive `404`.

#### `POST /admin/post_comment`: Comment or post a solution as admin

Request body: `roll` (admin roll number, default `EXT001`), `uid`, `solution` (default `false`), `body` (at least 5 characters).

- Returns `201` with the created comment.
- Only works on **open** issues.

#### `POST /create_user`: Create a student or admin

Request body:

| Field | Type | Description |
|-------|------|-------------|
| `calling_user_roll` | string | Roll number of the admin making the request |
| `roll` | string | Roll number of the new user |
| `role` | `"Admin"` or `"Student"` | Type of account to create |
| `name` | string | Name of the user (only used for admins) |

- Student roll numbers must be exactly 9 characters.
- A roll number that already exists (as either a student or an admin) is rejected with `409`.
- Returns `201` with `{"created": "<roll>", "role": "<role>"}`.

#### `DELETE /delete_issue/{issue_uid}`: Delete an issue

Query parameter: `roll` (admin roll number).

- Returns `204` with no content.
- Removes the issue, all of its comments, and the issue from every student's and admin's `subscribed_to` list.

#### `PATCH /set_issue_status/{issue_uid}`: Close or reopen an issue

Query parameters: `roll` (admin roll number), `status` (`open` or `closed`).

- Setting an issue to the status it already has returns a message saying so.
- Closed issues cannot receive new comments, subscriptions or votes.

#### `PATCH /set_ban/{student_roll}`: Ban or unban a student

Query parameters: `roll` (admin roll number), `banned` (`true` or `false`).

- Returns a message confirming the new state, or saying the student is already in that state.

#### `PATCH /admin/subscribe`: Subscribe an admin to an issue

Query parameters: `roll` (admin roll number), `uid` (issue UID).

#### `GET /admin/view_issues`: List all issues

Query parameter: `roll` (admin roll number). Same output as `/view_issues`.

#### `GET /admin/view_issues/{uid}`: View one issue

Same output as `/view_issues/{uid}`.

#### `GET /admin/view_comments/{uid}`: View comments of an issue

Same output as `/view_comments/{uid}`.

---

## Data Storage

All data lives in JSON files in the same folder as `API.py`. They are created automatically with sample data the first time they are needed.

| File | Contents |
|------|----------|
| `students.json` | `roll`, `banned`, `subscribed_to` (list of issue UIDs) |
| `admins.json` | `roll`, `name`, `subscribed_to` (list of issue UIDs) |
| `issues.json` | `uid`, `author`, `title`, `body`, `status` (`open` or `closed`), `subs` (list of roll numbers) |
| `comments.json` | `roll`, `uid` (issue UID), `body`, `solution`, `comment_no`, `votes` (list of roll numbers) |

Example issue:

```json
{
  "uid": 0,
  "author": "IC2026006",
  "title": "Who is JSON?",
  "body": "This guy keeps telling me I have to dump him",
  "status": "open",
  "subs": ["IC2026006"]
}
```

Example comment:

```json
{
  "roll": "IC2026006",
  "uid": 0,
  "body": "First time?",
  "solution": false,
  "comment_no": 1,
  "votes": []
}
```

**Seed data:** the app starts with four sample students (`IC2026001`, `IC2026006`, `BC2026029`, `IC2026052`), two admins (`EXT001` and `EXT002`), and one sample issue. To reset everything, stop the server and delete the four JSON files.

---

## Rules

- Issue UIDs are assigned automatically (highest existing UID + 1).
- Comment numbers (`comment_no`) are assigned per issue, starting from 1.
- Posting an issue automatically creates its first comment and subscribes the author.
- Closed issues are read-only for students: no comments, subscriptions or votes.
- Only comments flagged `solution: true` can be voted on.
- Each student can vote only once per solution.
- Banned students cannot post, comment, subscribe or vote.
- Deleting an issue also deletes its comments and removes it from all subscription lists.
- Roll numbers are unique across students and admins.

---

## Error Codes

| Code | Meaning | Typical cause |
|------|---------|---------------|
| `201` | Created | Issue, comment or user created successfully |
| `204` | No Content | Issue deleted successfully |
| `401` | Unauthorized | Roll number is missing |
| `403` | Forbidden | User is banned, or a student tried to use an admin endpoint |
| `404` | Not Found | User, issue, student or comment does not exist |
| `409` | Conflict | Issue is closed, or the roll number already exists |
| `422` | Unprocessable Entity | Invalid request data (for example a short title, a wrong roll length, or voting on a non-solution comment) |

---

## Example Usage

Post an issue:

```bash
curl -X POST http://127.0.0.1:8000/post_issue \
  -H "Content-Type: application/json" \
  -d '{"title": "Flush not working", "roll": "IC2026001", "body": "Sir the flush is not working, please look into it"}'
```

Comment with a proposed solution:

```bash
curl -X POST http://127.0.0.1:8000/post_comment \
  -H "Content-Type: application/json" \
  -d '{"roll": "IC2026006", "uid": 0, "solution": true, "body": "Have you tried considering the flush`s feelings before writing such an insensitive remark?!"}'
```

Vote on that solution (issue 0, comment 2):

```bash
curl -X PATCH http://127.0.0.1:8000/vote/IC2026001/0/2
```

Subscribe to an issue:

```bash
curl -X PATCH "http://127.0.0.1:8000/subscribe?roll=IC2026052&uid=0"
```

View all issues:

```bash
curl http://127.0.0.1:8000/view_issues
```

Close an issue as an admin:

```bash
curl -X PATCH "http://127.0.0.1:8000/set_issue_status/0?roll=EXT001&status=closed"
```

Ban a student as an admin:

```bash
curl -X PATCH "http://127.0.0.1:8000/set_ban/IC2026052?roll=EXT001&banned=true"
```

Create a new student as an admin:

```bash
curl -X POST http://127.0.0.1:8000/create_user \
  -H "Content-Type: application/json" \
  -d '{"calling_user_roll": "EXT001", "roll": "IC2026100", "role": "Student", "name": ""}'
```

---

## Project Structure

```
Dorm-Judge/
├── API.py          # The FastAPI application (all endpoints and helpers)
├── README.md       # Project documentation
├── students.json   # Auto-generated on first run
├── admins.json     # Auto-generated on first run
├── issues.json     # Auto-generated on first run
└── comments.json   # Auto-generated on first run
```

---
