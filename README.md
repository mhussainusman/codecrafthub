# CodeCraftHub Flask REST API

CodeCraftHub is a beginner-friendly Flask REST API for tracking courses that developers want to learn.

Course data is stored in a local `courses.json` file (no database). The API supports creating, viewing, updating, and deleting courses, plus a statistics endpoint.

## Project Overview

Each course contains:

- An automatically generated numeric ID (starts at `1`)
- A course name
- A course description
- A target completion date
- A learning status
- An automatically generated creation timestamp (UTC)

## Features

- Create, list, view, update, and delete courses
- Course statistics by status (`GET /api/courses/stats`)
- JSON file storage, auto-created if missing
- Auto-generated IDs and `created_at` timestamps
- Validation of required fields, status values, and `YYYY-MM-DD` dates
- Rejection of invalid calendar dates (e.g. `2027-02-30`)
- JSON errors for missing courses and file read/write failures

## Technologies Used

- Python 3
- Flask 3.0.0 / Werkzeug 3.0.1
- JSON file storage
- `curl` for API testing

No database, authentication, or user management is included.

## Project Structure

```text
codecrafthub/
│
├── app.py
├── requirements.txt
├── courses.json        (auto-created on first use)
└── README.md
```

- **`app.py`**: the whole Flask app: routes, validation, JSON file handling, error handling.
- **`requirements.txt`**: Python dependencies.
- **`courses.json`**: course data. Created automatically; do not create it manually.
- **`README.md`**: this documentation.

## Installation and Setup

### 1. Install Python

Install Python 3 from [python.org](https://www.python.org/downloads/), then verify:

```bash
python --version
```

On some systems use `python3 --version`.

### 2. Create the project directory

```bash
mkdir codecrafthub
cd codecrafthub
```

Place `app.py` and `requirements.txt` inside it.

### 3. Create a virtual environment (recommended)

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python app.py
```

On macOS/Linux you may need `python3 app.py`.

Expected output:

```text
CodeCraftHub API is starting...
Data will be stored in: /path/to/courses.json
API will be available at: http://localhost:5000
```

The API runs at `http://127.0.0.1:5000` (same as `http://localhost:5000`). Debug mode is on for local learning only; do not use it in production.

## Course Data Format

```json
{
  "id": 1,
  "name": "REST API Fundamentals",
  "description": "Learn HTTP methods, status codes, URLs, and JSON.",
  "target_date": "2026-12-31",
  "status": "Not Started",
  "created_at": "2026-12-02T12:00:00+00:00"
}
```

| Field | Description |
|---|---|
| `id` | Auto-generated integer |
| `name` | Required, non-empty string |
| `description` | Required, non-empty string |
| `target_date` | Required, strict `YYYY-MM-DD` (e.g. `2026-12-31`) |
| `status` | Required: `Not Started`, `In Progress`, or `Completed` |
| `created_at` | Auto-generated UTC timestamp |

Invalid dates: `2026-1-5` (missing leading zeros), `2026-02-30` (not a real date).

## API Endpoints

Base URL: `http://127.0.0.1:5000`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/courses` | Add a new course |
| GET | `/api/courses` | Get all courses |
| GET | `/api/courses/<id>` | Get one course |
| PUT | `/api/courses/<id>` | Update a course |
| DELETE | `/api/courses/<id>` | Delete a course |
| GET | `/api/courses/stats` | Course counts by status (bonus) |

### 1. Add a Course: `POST /api/courses`

All four fields are required. `id` and `created_at` are generated automatically.

Request body:

```json
{
  "name": "REST API Fundamentals",
  "description": "Learn HTTP methods, status codes, URLs, and JSON.",
  "target_date": "2026-12-31",
  "status": "Not Started"
}
```

Response: **`201 Created`**

```json
{
  "id": 1,
  "name": "REST API Fundamentals",
  "description": "Learn HTTP methods, status codes, URLs, and JSON.",
  "target_date": "2026-12-31",
  "status": "Not Started",
  "created_at": "2026-12-02T12:00:00+00:00"
}
```

### 2. Get All Courses: `GET /api/courses`

Response: **`200 OK`**: a JSON list of courses, or `[]` if there are none.

### 3. Get One Course: `GET /api/courses/<id>`

Example: `GET /api/courses/1`

Response: **`200 OK`**: the course object.

### 4. Update a Course: `PUT /api/courses/<id>`

Send **one or more** of `name`, `description`, `target_date`, `status`. Fields you leave out stay unchanged. `id` and `created_at` are never changed.

Request body:

```json
{
  "status": "In Progress"
}
```

Response: **`200 OK`**

```json
{
  "id": 1,
  "name": "REST API Fundamentals",
  "description": "Learn HTTP methods, status codes, URLs, and JSON.",
  "target_date": "2026-12-31",
  "status": "In Progress",
  "created_at": "2026-12-02T12:00:00+00:00"
}
```

### 5. Delete a Course: `DELETE /api/courses/<id>`

Response: **`200 OK`**

```json
{
  "message": "Course deleted successfully",
  "id": 1
}
```

### 6. Course Statistics (Bonus): `GET /api/courses/stats`

Response: **`200 OK`**

```json
{
  "total_courses": 3,
  "by_status": {
    "Not Started": 1,
    "In Progress": 1,
    "Completed": 1
  }
}
```

## Testing with `curl`

Start the app first. The commands use Bash-style line breaks; in Windows PowerShell use `curl.exe` with PowerShell quoting, or use Git Bash.

**Create a course**

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Python Basics",
    "description": "Learn Python fundamentals",
    "target_date": "2026-12-31",
    "status": "Not Started"
  }'
```

Expected: `201 Created`

**Get all courses**

```bash
curl http://localhost:5000/api/courses
```

**Get course 1**

```bash
curl http://localhost:5000/api/courses/1
```

**Update course 1 (status only)**

```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```

**Get statistics**

```bash
curl http://localhost:5000/api/courses/stats
```

**Delete course 1**

```bash
curl -X DELETE http://localhost:5000/api/courses/1
```

Verify that all endpoints respond correctly, data persists in `courses.json`, and errors are handled (see below).

## Error Handling

All errors return JSON.

| Status code | Meaning |
|---|---|
| `200 OK` | Request succeeded |
| `201 Created` | Course created |
| `400 Bad Request` | Missing or invalid data |
| `404 Not Found` | Course does not exist |
| `500 Internal Server Error` | File storage error or unexpected server error |

**Missing required fields** (POST):

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Incomplete Course"}'
```

`400`:

```json
{"error": "Missing required field(s): description, target_date, status"}
```

**Invalid status:** `400`:

```json
{"error": "status must be one of: 'Not Started', 'In Progress', or 'Completed'"}
```

**Invalid target date:** `400`:

```json
{"error": "target_date must use YYYY-MM-DD format"}
```

**Empty PUT body or no valid fields:** `400`:

```json
{"error": "Provide at least one of: name, description, target_date, status"}
```

**Invalid JSON body:** `400`:

```json
{"error": "Request body must be a JSON object"}
```

**Course not found** (GET, PUT, DELETE): `404`:

```json
{"error": "Course not found"}
```

**File storage error:** `500`:

```json
{
  "error": "File storage error",
  "message": "Unable to read courses.json: ..."
}
```

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `python: command not found` | Python not installed or not on PATH | Install Python 3; try `python3` instead of `python` |
| `ModuleNotFoundError: No module named 'flask'` | Dependencies not installed, or venv not active | Activate the venv, then run `pip install -r requirements.txt` |
| `Address already in use` / port 5000 busy | Another program (or old Flask run) uses port 5000 | Stop the other process, or change the port in `app.run(debug=True, port=5001)` |
| `curl: (7) Failed to connect` | Flask is not running | Start `python app.py` in another terminal and keep it open |
| `400` "Request body must be a JSON object" | Invalid JSON or missing header | Add `-H "Content-Type: application/json"` and check quotes/braces |
| `400` date error | Wrong date format or fake date | Use `YYYY-MM-DD` with leading zeros, e.g. `2027-01-05` |
| `400` status error | Wrong spelling or case | Use exactly `Not Started`, `In Progress`, or `Completed` |
| `404` Course not found | ID does not exist (maybe deleted) | Call `GET /api/courses` to see valid IDs |
| `500` "File storage error" | `courses.json` is corrupted, not a JSON list, or not writable | Fix the JSON, or delete `courses.json` (a fresh one is auto-created); check folder permissions |
| `curl` quoting errors on Windows | PowerShell quoting differs from Bash | Use Git Bash, or `curl.exe` with escaped quotes |

## Notes

- IDs are integers starting at `1`; new ID = highest existing ID + 1, so deleted IDs are never reused.
- `courses.json` must stay valid JSON.
- A JSON file is fine for learning, but not for many simultaneous users.
- This project is intended for local learning and development.
