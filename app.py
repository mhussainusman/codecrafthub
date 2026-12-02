"""
CodeCraftHub - Simple Course REST API

This Flask application provides CRUD operations for courses.

Data is stored in a local JSON file named courses.json.
No database or authentication is required.
"""

import json
import os
from datetime import datetime, timezone
from json import JSONDecodeError

from flask import Flask, jsonify, request


# Create the Flask application
app = Flask(__name__)


# Store courses.json in the same folder as this app.py file
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "courses.json")


# The only status values allowed for a course (tuple keeps a fixed order)
VALID_STATUSES = ("Not Started", "In Progress", "Completed")

# Fields a client is allowed to set or change
EDITABLE_FIELDS = ("name", "description", "target_date", "status")

STATUS_ERROR = (
    "status must be one of: "
    "'Not Started', 'In Progress', or 'Completed'"
)


class StorageError(Exception):
    """Raised when courses.json cannot be read or written."""

    pass


def save_courses(courses):
    """
    Save the list of courses to courses.json.
    The file is created automatically if it does not already exist.
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            # indent=4 makes the JSON file easier to read
            json.dump(courses, file, indent=4)

    except (OSError, TypeError) as error:
        raise StorageError(f"Unable to write courses.json: {error}") from error


def load_courses():
    """
    Load courses from courses.json.
    If the file does not exist, create it with an empty list.
    """
    if not os.path.exists(DATA_FILE):
        save_courses([])
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            courses = json.load(file)

        # The file must contain a list of courses
        if not isinstance(courses, list):
            raise StorageError("courses.json must contain a JSON list")

        return courses

    except FileNotFoundError:
        # File removed between the exists() check and open()
        save_courses([])
        return []

    except (OSError, JSONDecodeError) as error:
        raise StorageError(f"Unable to read courses.json: {error}") from error


def get_next_course_id(courses):
    """
    Return the next course ID (starts at 1).
    Uses highest existing ID + 1, so deleted IDs are never reused.
    """
    existing_ids = [
        course["id"]
        for course in courses
        if isinstance(course.get("id"), int)
    ]

    if not existing_ids:
        return 1

    return max(existing_ids) + 1


def validate_course_data(data, partial=False):
    """
    Validate the data sent by a client.

    partial=False -> all editable fields are required (POST).
    partial=True  -> at least one editable field is required (PUT).

    Returns None when valid, or an error message when invalid.
    """
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if partial:
        if not any(field in data for field in EDITABLE_FIELDS):
            return (
                "Provide at least one of: "
                + ", ".join(EDITABLE_FIELDS)
            )
    else:
        missing_fields = [f for f in EDITABLE_FIELDS if f not in data]

        if missing_fields:
            return "Missing required field(s): " + ", ".join(missing_fields)

    # Name must be a non-empty string
    if "name" in data:
        if not isinstance(data["name"], str) or not data["name"].strip():
            return "name must be a non-empty string"

    # Description must be a non-empty string
    if "description" in data:
        if (
            not isinstance(data["description"], str)
            or not data["description"].strip()
        ):
            return "description must be a non-empty string"

    # target_date must be a string with the exact YYYY-MM-DD structure
    if "target_date" in data:
        target_date = data["target_date"]

        if not isinstance(target_date, str):
            return "target_date must use YYYY-MM-DD format"

        # Check length, separators, and ASCII digits (forces leading zeros)
        has_correct_structure = (
            len(target_date) == 10
            and target_date.isascii()
            and target_date[4] == "-"
            and target_date[7] == "-"
            and target_date[:4].isdigit()
            and target_date[5:7].isdigit()
            and target_date[8:10].isdigit()
        )

        if not has_correct_structure:
            return "target_date must use YYYY-MM-DD format"

        # Make sure it is a real calendar date (rejects 2027-02-30)
        try:
            datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError:
            return "target_date must use YYYY-MM-DD format"

    # status must be a string AND one of the allowed values
    if "status" in data:
        status = data["status"]

        if not isinstance(status, str) or status not in VALID_STATUSES:
            return STATUS_ERROR

    return None


def find_course(courses, course_id):
    """Return the course with the given ID, or None."""
    return next(
        (course for course in courses if course.get("id") == course_id),
        None,
    )


@app.errorhandler(StorageError)
def handle_storage_error(error):
    """Return a helpful response when courses.json cannot be read/written."""
    return jsonify({
        "error": "File storage error",
        "message": str(error),
    }), 500


@app.errorhandler(500)
def handle_internal_server_error(error):
    """Handle unexpected server errors without exposing internal details."""
    return jsonify({
        "error": "Internal server error",
        "message": "An unexpected error occurred.",
    }), 500


@app.post("/api/courses")
def add_course():
    """POST /api/courses - add a new course."""
    # silent=True returns None on bad JSON instead of an HTML error page
    data = request.get_json(silent=True)

    validation_error = validate_course_data(data)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    courses = load_courses()

    new_course = {
        "id": get_next_course_id(courses),
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"],
        "status": data["status"],
        # UTC timestamp in ISO 8601 format
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    courses.append(new_course)
    save_courses(courses)

    return jsonify(new_course), 201


@app.get("/api/courses")
def get_all_courses():
    """GET /api/courses - return all courses."""
    return jsonify(load_courses()), 200


# NOTE: <int:course_id> means "stats" never matches this route,
# so /api/courses/stats below works without conflict.
@app.get("/api/courses/stats")
def get_course_stats():
    """GET /api/courses/stats - total courses and count per status."""
    courses = load_courses()

    by_status = {status: 0 for status in VALID_STATUSES}

    for course in courses:
        if course.get("status") in by_status:
            by_status[course["status"]] += 1

    return jsonify({
        "total_courses": len(courses),
        "by_status": by_status,
    }), 200


@app.get("/api/courses/<int:course_id>")
def get_course(course_id):
    """GET /api/courses/1 - return one course."""
    course = find_course(load_courses(), course_id)

    if course is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(course), 200


@app.put("/api/courses/<int:course_id>")
def update_course(course_id):
    """
    PUT /api/courses/1 - update an existing course.

    Send one or more of: name, description, target_date, status.
    Fields not sent stay unchanged. id and created_at are never changed.
    """
    data = request.get_json(silent=True)

    validation_error = validate_course_data(data, partial=True)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    courses = load_courses()
    course = find_course(courses, course_id)

    if course is None:
        return jsonify({"error": "Course not found"}), 404

    # Copy only the editable fields that were sent
    for field in EDITABLE_FIELDS:
        if field in data:
            value = data[field]
            if field in ("name", "description"):
                value = value.strip()
            course[field] = value

    save_courses(courses)

    return jsonify(course), 200


@app.delete("/api/courses/<int:course_id>")
def delete_course(course_id):
    """DELETE /api/courses/1 - delete a course."""
    courses = load_courses()

    if find_course(courses, course_id) is None:
        return jsonify({"error": "Course not found"}), 404

    remaining_courses = [
        course for course in courses if course.get("id") != course_id
    ]

    save_courses(remaining_courses)

    return jsonify({
        "message": "Course deleted successfully",
        "id": course_id,
    }), 200


if __name__ == "__main__":
    print("CodeCraftHub API is starting...")
    print(f"Data will be stored in: {DATA_FILE}")
    print("API will be available at: http://localhost:5000")

    # debug=True is for learning/development only. Turn off in production.
    app.run(debug=True)
