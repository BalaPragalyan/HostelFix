"""
HostelFix - Main Flask REST Application & Web Server
Provides APIs for complaint submission, live tracking, warden management,
status pipelines, analytics metrics, and CSV reporting.
"""

import os
from flask import Flask, request, jsonify, render_template, Response
from flask_cors import CORS
from database import (
    init_db, create_complaint, get_complaints, get_complaint_by_ref,
    update_complaint_status, get_staff_list, get_dashboard_stats,
    export_complaints_csv
)
from seed_data import seed_database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)
CORS(app)

# Ensure DB is initialized and seeded on startup
with app.app_context():
    init_db()
    seed_database(force=False)

@app.route("/")
def index():
    """Renders the main unified HostelFix single-page web app."""
    return render_template("index.html")

# ==========================================
# REST API ENDPOINTS
# ==========================================

@app.route("/api/complaints", methods=["POST"])
def submit_complaint():
    """
    Submits a new student complaint.
    Payload: { student_name, student_email, student_phone, room_number, block_name, floor_number, category, urgency, title, description }
    Returns: newly created complaint object with unique reference_id (#HST-XXXX)
    """
    try:
        data = request.get_json() or {}
        
        # Validation
        if not data.get("title") or not data.get("title").strip():
            return jsonify({"success": False, "error": "Issue title / summary is required"}), 400
        
        if not data.get("room_number") or not data.get("room_number").strip():
            return jsonify({"success": False, "error": "Room number is required"}), 400

        if not data.get("block_name") or not data.get("block_name").strip():
            return jsonify({"success": False, "error": "Hostel block name is required"}), 400

        if not data.get("category") or not data.get("category").strip():
            return jsonify({"success": False, "error": "Category is required"}), 400

        complaint = create_complaint(data)
        return jsonify({
            "success": True,
            "message": f"Complaint successfully registered with Reference ID {complaint['reference_id']}",
            "data": complaint
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/complaints", methods=["GET"])
def list_complaints():
    """
    Lists all complaints with optional filtering by status, block, category, urgency, search query, or room.
    Query params: ?status=&block_name=&category=&urgency=&search=&room_number=
    """
    try:
        filters = {
            "status": request.args.get("status"),
            "block_name": request.args.get("block_name"),
            "category": request.args.get("category"),
            "urgency": request.args.get("urgency"),
            "search": request.args.get("search"),
            "room_number": request.args.get("room_number")
        }
        complaints = get_complaints(filters)
        return jsonify({
            "success": True,
            "count": len(complaints),
            "data": complaints
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/complaints/<path:ref_id>", methods=["GET"])
def track_complaint(ref_id):
    """
    Tracks a specific complaint by reference ID and returns full details + chronological history.
    """
    try:
        complaint = get_complaint_by_ref(ref_id)
        if not complaint:
            return jsonify({"success": False, "error": f"No complaint found matching Reference ID '{ref_id}'"}), 404
        
        return jsonify({
            "success": True,
            "data": complaint
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/complaints/<path:ref_id>/status", methods=["PATCH"])
def update_status(ref_id):
    """
    Updates the status pipeline and assignment for a complaint.
    Payload: { status, changed_by, staff_id, staff_notes, resolution_notes }
    Valid statuses: 'Submitted', 'Assigned', 'In Progress', 'Resolved'
    """
    try:
        data = request.get_json() or {}
        new_status = data.get("status")
        valid_statuses = ["Submitted", "Assigned", "In Progress", "Resolved"]
        
        if not new_status or new_status not in valid_statuses:
            return jsonify({
                "success": False,
                "error": f"Invalid status '{new_status}'. Allowed values: {', '.join(valid_statuses)}"
            }), 400

        changed_by = data.get("changed_by", "Hostel Warden")
        staff_id = data.get("staff_id")
        staff_notes = data.get("staff_notes")
        resolution_notes = data.get("resolution_notes")

        updated = update_complaint_status(
            ref_id=ref_id,
            new_status=new_status,
            changed_by=changed_by,
            staff_id=staff_id,
            staff_notes=staff_notes,
            resolution_notes=resolution_notes
        )

        if not updated:
            return jsonify({"success": False, "error": f"Complaint '{ref_id}' not found"}), 404

        return jsonify({
            "success": True,
            "message": f"Complaint {ref_id} status updated to '{new_status}'",
            "data": updated
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/stats", methods=["GET"])
def dashboard_stats():
    """
    Returns high-level statistics and category/block breakdowns for the Warden Command Center.
    """
    try:
        stats = get_dashboard_stats()
        return jsonify({
            "success": True,
            "data": stats
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/staff", methods=["GET"])
def staff_roster():
    """Returns the list of campus maintenance technicians."""
    try:
        staff = get_staff_list()
        return jsonify({
            "success": True,
            "data": staff
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/seed", methods=["POST"])
def reset_seed():
    """Resets database and populates fresh sample demonstration data."""
    try:
        seed_database(force=True)
        return jsonify({
            "success": True,
            "message": "Database successfully re-seeded with realistic mock complaints & technicians"
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/export", methods=["GET"])
def export_csv():
    """Exports all complaint records as downloadable CSV spreadsheet."""
    try:
        csv_data = export_complaints_csv()
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment;filename=hostelfix_complaints_report.csv"}
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
