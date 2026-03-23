# CodeCraftHub Learning Platform API

CodeCraftHub is a beginner-friendly REST API project built with Python and Flask.  
It helps developers track courses they want to learn, using a simple JSON file instead of a database.

## Features

- Create, read, update, and delete courses (full CRUD).
- Store course data in `courses.json`.
- Validate required fields, date format, and allowed status values.
- Return clear JSON error messages for common API problems.
- Auto-create `courses.json` if it does not exist.

## Tech Stack

- Python 3.10+ (works on most modern Python 3 versions)
- Flask
- JSON file storage (`courses.json`)

## Project Structure

```text
codecrafthub/
├── app.py             # Main Flask REST API
├── requirements.txt   # Dependencies
├── README.md          # Project guide
└── courses.json       # Data file (auto-created at runtime)
```

## Installation (Step by Step)

1. Open terminal in the project folder:

```bash
cd codecrafthub
```

1. (Recommended) create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
python app.py
```

You should see output similar to:

- `CodeCraftHub API is starting...`
- `Data file path: .../courses.json`
- `API URL: http://localhost:5000`

## API Endpoints

Base URL: `http://localhost:5000`

### 1) Create Course

- **Method:** `POST`
- **Endpoint:** `/api/courses`

Request body:

```json
{
  "name": "Flask Fundamentals",
  "description": "Learn routing, request handling, and responses",
  "target_date": "2026-06-30",
  "status": "Not Started"
}
```

### 2) Get All Courses

- **Method:** `GET`
- **Endpoint:** `/api/courses`

### 3) Get Course by ID

- **Method:** `GET`
- **Endpoint:** `/api/courses/<id>`

Example: `/api/courses/1`

### 4) Update Course

- **Method:** `PUT`
- **Endpoint:** `/api/courses/<id>`
- Partial update is supported (you can send only the fields you want to change).

Example body:

```json
{
  "status": "In Progress"
}
```

### 5) Delete Course

- **Method:** `DELETE`
- **Endpoint:** `/api/courses/<id>`

## Course Fields

Each course contains:

- `id` (integer, auto-generated, starts from 1)
- `name` (string, required)
- `description` (string, required)
- `target_date` (string, required, format `YYYY-MM-DD`)
- `status` (string, required: `Not Started`, `In Progress`, `Completed`)
- `created_at` (string timestamp, auto-generated)

## Testing with curl

### Create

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

### Get all

```bash
curl http://localhost:5000/api/courses
```

### Get one

```bash
curl http://localhost:5000/api/courses/1
```

### Update

```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Completed"
  }'
```

### Delete

```bash
curl -X DELETE http://localhost:5000/api/courses/1
```

## Error Test Cases

### Missing required field

Send a POST request without `description` and expect `400 Bad Request`.

### Invalid status

Send `status: "Paused"` and expect `400 Bad Request`.

### Invalid date format

Send `target_date: "31-12-2026"` and expect `400 Bad Request`.

### Course not found

Call `GET /api/courses/999` and expect `404 Not Found`.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'flask'`**  
  Run `pip install -r requirements.txt`.

- **Port 5000 already in use**  
  Stop the process using port 5000, or change the port in `app.py`.

- **Invalid JSON errors**  
  Check if your request body is valid JSON and has double quotes around keys/strings.

- **PowerShell execution policy blocks venv activation**  
  Use:
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Learning Notes

This project intentionally avoids authentication and databases to focus on REST API fundamentals:

- Routing and HTTP methods
- Request validation
- JSON responses
- Basic persistence with file I/O
