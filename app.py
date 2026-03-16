from flask import Flask, jsonify, request
from datetime import datetime
import uuid

app = Flask(__name__)

# in-memory "database" - just a dict for now
tasks = {}

# helper to make sure task exists
def get_task_or_404(task_id):
    task = tasks.get(task_id)
    if not task:
        return None, jsonify({"error": "Task not found"}), 404
    return task, None, None



# GET /tasks list all tasks

@app.route("/tasks", methods=["GET"])
def get_all_tasks():
    # optional filter 
    status_filter = request.args.get("status")
    result = list(tasks.values())
    if status_filter:
        result = [t for t in result if t["status"] == status_filter]
    return jsonify({"tasks": result, "count": len(result)}), 200



# GET /tasks/<id> get single task

@app.route("/tasks/<task_id>", methods=["GET"])
def get_task(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code
    return jsonify(task), 200


# POST /tasks create new task

@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "title is required"}), 400

    task_id = str(uuid.uuid4())[:8]   # short id is fine for demo
    new_task = {
        "id": task_id,
        "title": data["title"],
        "description": data.get("description", ""),
        "priority": data.get("priority", "medium"),
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    tasks[task_id] = new_task
    return jsonify(new_task), 201



# POST /tasks/<id>/comments   add a comment to a task

@app.route("/tasks/<task_id>/comments", methods=["POST"])
def add_comment(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "comment text is required"}), 400

    comment = {
        "id": str(uuid.uuid4())[:6],
        "text": data["text"],
        "author": data.get("author", "anonymous"),
        "timestamp": datetime.now().isoformat()
    }

    # add comments list if it doesnt exist yet
    if "comments" not in task:
        task["comments"] = []
    task["comments"].append(comment)

    return jsonify({"message": "comment added", "comment": comment}), 201



# PUT /tasks/<id> full replace of a task

@app.route("/tasks/<task_id>", methods=["PUT"])
def replace_task(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "title is required for full update"}), 400

    # PUT replaces the whole thing but keep th id and created_at
    updated = {
        "id": task_id,
        "title": data["title"],
        "description": data.get("description", ""),
        "priority": data.get("priority", "medium"),
        "status": data.get("status", "pending"),
        "created_at": task["created_at"],
        "updated_at": datetime.now().isoformat()
    }
    tasks[task_id] = updated
    return jsonify(updated), 200



# PUT /tasks/<id>/assign  assign task to user 

@app.route("/tasks/<task_id>/assign", methods=["PUT"])
def assign_task(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    data = request.get_json()
    if not data or "assignee" not in data:
        return jsonify({"error": "assignee is required"}), 400

    # replaces assignee entirely
    task["assignee"] = data["assignee"]
    task["assigned_at"] = datetime.now().isoformat()
    return jsonify({"message": "task assigned", "task": task}), 200



# PATCH /tasks/<id>    partial update

@app.route("/tasks/<task_id>", methods=["PATCH"])
def update_task(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    data = request.get_json()
    if not data:
        return jsonify({"error": "no data provided"}), 400

    allowed_fields = ["title", "description", "priority", "status"]
    for field in allowed_fields:
        if field in data:
            task[field] = data[field]

    task["updated_at"] = datetime.now().isoformat()
    return jsonify(task), 200



# PATCH /tasks/<id>/status   update just the status

@app.route("/tasks/<task_id>/status", methods=["PATCH"])
def update_status(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    data = request.get_json()
    valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
    new_status = data.get("status") if data else None

    if not new_status or new_status not in valid_statuses:
        return jsonify({"error": f"status must be one of {valid_statuses}"}), 400

    task["status"] = new_status
    task["updated_at"] = datetime.now().isoformat()
    return jsonify({"message": "status updated", "task": task}), 200



# DELETE /tasks/<id>   delete one task

@app.route("/tasks/<task_id>", methods=["DELETE"])
def delete_task(task_id):
    task, err, code = get_task_or_404(task_id)
    if err:
        return err, code

    del tasks[task_id]
    return jsonify({"message": f"task {task_id} deleted"}), 200



# DELETE /taks clear ALL tasks (dangerous but useful for testing lol)

@app.route("/tasks", methods=["DELETE"])
def delete_all_tasks():
    count = len(tasks)
    tasks.clear()
    return jsonify({"message": f"deleted all {count} tasks"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)