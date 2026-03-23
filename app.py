from datetime import datetime
import json
import os
from typing import Dict, List, Tuple

from flask import Flask, jsonify, request

app = Flask(__name__)

# Data file used for simple JSON storage (no database required).
DATA_FILE = "courses.json"
VALID_STATUSES = {"Not Started", "In Progress", "Completed"}


def ensure_data_file() -> None:
    """Create courses.json automatically if it does not exist."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=2)


def load_courses() -> Tuple[List[Dict], str]:
    """
    Load courses from JSON storage.
    Returns (courses, error_message). error_message is empty on success.
    """
    try:
        ensure_data_file()
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            if not isinstance(data, list):
                return [], "Invalid data format in courses.json (expected a list)."
            return data, ""
    except json.JSONDecodeError:
        return [], "courses.json contains invalid JSON."
    except OSError as exc:
        return [], f"Could not read data file: {exc}"


def save_courses(courses: List[Dict]) -> str:
    """
    Save all courses back to JSON storage.
    Returns empty string on success, or an error message on failure.
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(courses, file, indent=2, ensure_ascii=False)
        return ""
    except OSError as exc:
        return f"Could not write data file: {exc}"


def get_next_id(courses: List[Dict]) -> int:
    """Generate the next ID starting at 1."""
    if not courses:
        return 1
    return max(course.get("id", 0) for course in courses) + 1


def parse_json_body() -> Tuple[Dict, str]:
    """Safely parse request JSON body."""
    data = request.get_json(silent=True)
    if data is None:
        return {}, "Request body must be valid JSON."
    if not isinstance(data, dict):
        return {}, "Request JSON must be an object."
    return data, ""


def validate_date_yyyy_mm_dd(date_text: str) -> bool:
    """Validate date format YYYY-MM-DD."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_required_fields(data: Dict) -> str:
    """Validate required fields for creating a course."""
    required_fields = ["name", "description", "target_date", "status"]
    for field in required_fields:
        value = data.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            return f"Missing required field: {field}"

    if data["status"] not in VALID_STATUSES:
        return (
            'Invalid status value. Must be one of: '
            '"Not Started", "In Progress", "Completed".'
        )

    if not validate_date_yyyy_mm_dd(data["target_date"]):
        return "Invalid target_date format. Use YYYY-MM-DD."

    return ""


def validate_optional_update_fields(data: Dict) -> str:
    """Validate fields that appear in update payload."""
    if "status" in data and data["status"] not in VALID_STATUSES:
        return (
            'Invalid status value. Must be one of: '
            '"Not Started", "In Progress", "Completed".'
        )

    if "target_date" in data and not validate_date_yyyy_mm_dd(data["target_date"]):
        return "Invalid target_date format. Use YYYY-MM-DD."

    text_fields = ["name", "description"]
    for field in text_fields:
        if field in data and (not isinstance(data[field], str) or not data[field].strip()):
            return f"Field '{field}' must be a non-empty string."

    return ""


@app.route("/api/courses", methods=["POST"])
def add_course():
    """Create a new course."""
    data, parse_error = parse_json_body()
    if parse_error:
        return jsonify({"success": False, "error": parse_error}), 400

    validation_error = validate_required_fields(data)
    if validation_error:
        return jsonify({"success": False, "error": validation_error}), 400

    courses, load_error = load_courses()
    if load_error:
        return jsonify({"success": False, "error": load_error}), 500

    new_course = {
        "id": get_next_id(courses),
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    courses.append(new_course)
    save_error = save_courses(courses)
    if save_error:
        return jsonify({"success": False, "error": save_error}), 500

    return (
        jsonify(
            {
                "success": True,
                "message": "Course added successfully.",
                "course": new_course,
            }
        ),
        201,
    )


@app.route("/api/courses", methods=["GET"])
def get_all_courses():
    """Return all courses."""
    courses, load_error = load_courses()
    if load_error:
        return jsonify({"success": False, "error": load_error}), 500

    return jsonify({"success": True, "count": len(courses), "courses": courses}), 200


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id: int):
    """Return one course by ID."""
    courses, load_error = load_courses()
    if load_error:
        return jsonify({"success": False, "error": load_error}), 500

    course = next((item for item in courses if item.get("id") == course_id), None)
    if not course:
        return jsonify({"success": False, "error": "Course not found."}), 404

    return jsonify({"success": True, "course": course}), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id: int):
    """Update an existing course (partial updates allowed)."""
    data, parse_error = parse_json_body()
    if parse_error:
        return jsonify({"success": False, "error": parse_error}), 400

    if not data:
        return jsonify({"success": False, "error": "At least one field is required."}), 400

    validation_error = validate_optional_update_fields(data)
    if validation_error:
        return jsonify({"success": False, "error": validation_error}), 400

    courses, load_error = load_courses()
    if load_error:
        return jsonify({"success": False, "error": load_error}), 500

    course_index = next(
        (index for index, item in enumerate(courses) if item.get("id") == course_id),
        None,
    )
    if course_index is None:
        return jsonify({"success": False, "error": "Course not found."}), 404

    # Update only the provided fields.
    for field in ["name", "description", "target_date", "status"]:
        if field in data:
            courses[course_index][field] = data[field].strip() if isinstance(data[field], str) else data[field]

    save_error = save_courses(courses)
    if save_error:
        return jsonify({"success": False, "error": save_error}), 500

    return (
        jsonify(
            {
                "success": True,
                "message": "Course updated successfully.",
                "course": courses[course_index],
            }
        ),
        200,
    )


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id: int):
    """Delete one course by ID."""
    courses, load_error = load_courses()
    if load_error:
        return jsonify({"success": False, "error": load_error}), 500

    course_index = next(
        (index for index, item in enumerate(courses) if item.get("id") == course_id),
        None,
    )
    if course_index is None:
        return jsonify({"success": False, "error": "Course not found."}), 404

    deleted_course = courses.pop(course_index)
    save_error = save_courses(courses)
    if save_error:
        return jsonify({"success": False, "error": save_error}), 500

    return (
        jsonify(
            {
                "success": True,
                "message": "Course deleted successfully.",
                "deleted_course": deleted_course,
            }
        ),
        200,
    )


if __name__ == "__main__":
    print("CodeCraftHub API is starting...")
    print(f"Data file path: {os.path.abspath(DATA_FILE)}")
    print("API URL: http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
