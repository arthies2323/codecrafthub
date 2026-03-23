# CodeCraftHub API Test Cases (Beginner Friendly)

Make sure the API is running first:

```bash
python app.py
```

Base URL used in all commands:

```text
http://localhost:5000
```

---

## 1) Create a course (success)

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Python Basics",
    "description": "Learn Python fundamentals including functions and loops",
    "target_date": "2026-12-31",
    "status": "Not Started"
  }'
```

Expected:

- HTTP `201`
- JSON with `success: true`
- returned course with `id`, `created_at`

## 2) Get all courses

```bash
curl http://localhost:5000/api/courses
```

Expected:

- HTTP `200`
- JSON with `count` and `courses` list

## 3) Get one course by ID

```bash
curl http://localhost:5000/api/courses/1
```

Expected:

- HTTP `200`
- JSON with `course`

## 4) Update a course (success)

```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "In Progress"
  }'
```

Expected:

- HTTP `200`
- JSON with updated `course`

## 5) Delete a course (success)

```bash
curl -X DELETE http://localhost:5000/api/courses/1
```

Expected:

- HTTP `200`
- JSON with deleted object

---

## Error Scenario Tests

## 6) POST with missing required fields

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Incomplete course"
  }'
```

Expected:

- HTTP `400`
- error says missing required field

## 7) POST with invalid status

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Testing",
    "description": "Status validation test",
    "target_date": "2026-11-20",
    "status": "Paused"
  }'
```

Expected:

- HTTP `400`
- error says invalid status

## 8) POST with invalid date format

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Date validation",
    "description": "Date format test",
    "target_date": "20-11-2026",
    "status": "Not Started"
  }'
```

Expected:

- HTTP `400`
- error says date must be `YYYY-MM-DD`

## 9) GET non-existent course

```bash
curl http://localhost:5000/api/courses/999
```

Expected:

- HTTP `404`
- error says course not found

## 10) PUT non-existent course

```bash
curl -X PUT http://localhost:5000/api/courses/999 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Completed"
  }'
```

Expected:

- HTTP `404`

## 11) DELETE non-existent course

```bash
curl -X DELETE http://localhost:5000/api/courses/999
```

Expected:

- HTTP `404`

## 12) Invalid JSON body

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{invalid_json}'
```

Expected:

- HTTP `400`
- error says request body must be valid JSON
