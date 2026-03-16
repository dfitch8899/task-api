#!/usr/bin/env python3
"""
Start the server first: python app.py
"""

import requests
import json

BASE = "http://localhost:5000"

def pretty(label, resp):
    print(f"\n{'='*50}")
    print(f"  {label}  [{resp.status_code}]")
    print('='*50)
    try:
        print(json.dumps(resp.json(), indent=2))
    except:
        print(resp.text)

# 1. POST /tasks  (create task 1)
r = requests.post(f"{BASE}/tasks", json={
    "title": "Build REST API",
    "description": "For CS class assignment",
    "priority": "high"
})
pretty("POST /tasks (create task 1)", r)
task1_id = r.json()["id"]

#2. POST /tasks  (create task 2)
r = requests.post(f"{BASE}/tasks", json={
    "title": "Study for midterm",
    "priority": "medium"
})
pretty("POST /tasks (create task 2)", r)
task2_id = r.json()["id"]

#3. GET /tasks  (list all)
r = requests.get(f"{BASE}/tasks")
pretty("GET /tasks (all tasks)", r)

#4. GET /tasks/<id>  (single)
r = requests.get(f"{BASE}/tasks/{task1_id}")
pretty(f"GET /tasks/{task1_id} (single task)", r)

#5. POST /tasks/<id>/comments
r = requests.post(f"{BASE}/tasks/{task1_id}/comments", json={
    "text": "Remember to add error handling",
    "author": "Devin"
})
pretty(f"POST /tasks/{task1_id}/comments", r)

#6. PUT /tasks/<id>  (full replace)
r = requests.put(f"{BASE}/tasks/{task1_id}", json={
    "title": "Build REST API (updated)",
    "description": "Flask with 10 endpoints",
    "priority": "high",
    "status": "in_progress"
})
pretty(f"PUT /tasks/{task1_id} (full replace)", r)

# 7. PUT /tasks/<id>/assign
r = requests.put(f"{BASE}/tasks/{task2_id}/assign", json={
    "assignee": "Devin Fitch"
})
pretty(f"PUT /tasks/{task2_id}/assign", r)

#8. PATCH /tasks/<id>  (partial update)
r = requests.patch(f"{BASE}/tasks/{task1_id}", json={
    "priority": "low"
})
pretty(f"PATCH /tasks/{task1_id} (priority update)", r)

#9. PATCH /tasks/<id>/status
r = requests.patch(f"{BASE}/tasks/{task2_id}/status", json={
    "status": "completed"
})
pretty(f"PATCH /tasks/{task2_id}/status", r)

# 10. DELETE /tasks/<id>
r = requests.delete(f"{BASE}/tasks/{task1_id}")
pretty(f"DELETE /tasks/{task1_id}", r)

#11. DELETE /tasks  (clear all)
r = requests.delete(f"{BASE}/tasks")
pretty("DELETE /tasks (clear all)", r)

# verify empty
r = requests.get(f"{BASE}/tasks")
pretty("GET /tasks (should be empty now)", r)

print("\n✅ All endpoints tested!")