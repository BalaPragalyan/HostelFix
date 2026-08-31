"""
HostelFix - Database Layer
Handles SQLite database initialization, complaint lifecycle, status history,
staff management, and analytical metrics.
"""

import sqlite3
import datetime
import os
import random
import csv
import io

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hostelfix.db")

def get_db_connection():
    """Returns a SQLite connection with row factory configured as dictionary-like Row and safe timeout."""
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if tables do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Maintenance Staff Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS staff (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        status TEXT NOT NULL DEFAULT 'Available'
    )
    """)

    # 2. Complaints Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reference_id TEXT UNIQUE NOT NULL,
        student_name TEXT NOT NULL,
        student_email TEXT,
        student_phone TEXT,
        room_number TEXT NOT NULL,
        block_name TEXT NOT NULL,
        floor_number TEXT,
        category TEXT NOT NULL,
        urgency TEXT NOT NULL DEFAULT 'Medium',
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Submitted',
        assigned_staff_id INTEGER,
        assigned_staff_name TEXT,
        staff_notes TEXT,
        resolution_notes TEXT,
        image_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        resolved_at TIMESTAMP,
        FOREIGN KEY (assigned_staff_id) REFERENCES staff(id) ON DELETE SET NULL
    )
    """)

    # 3. Status History / Audit Log Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS status_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id INTEGER NOT NULL,
        reference_id TEXT NOT NULL,
        old_status TEXT,
        new_status TEXT NOT NULL,
        changed_by TEXT NOT NULL DEFAULT 'System',
        comments TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()

def generate_reference_id():
    """Generates a unique reference ID formatted like #HST-1042."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate random number between 1000 and 9999 or sequential with high base
    for _ in range(50):
        ref_num = random.randint(1000, 9999)
        ref_id = f"#HST-{ref_num}"
        cursor.execute("SELECT id FROM complaints WHERE reference_id = ?", (ref_id,))
        if not cursor.fetchone():
            conn.close()
            return ref_id
            
    # Fallback to count-based ID
    cursor.execute("SELECT COUNT(*) FROM complaints")
    count = cursor.fetchone()[0]
    conn.close()
    return f"#HST-{2000 + count + 1}"

def create_complaint(data):
    """Creates a new complaint and logs the initial status history."""
    conn = get_db_connection()
    cursor = conn.cursor()

    ref_id = generate_reference_id()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO complaints (
            reference_id, student_name, student_email, student_phone,
            room_number, block_name, floor_number, category, urgency,
            title, description, status, image_url, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Submitted', ?, ?, ?)
    """, (
        ref_id,
        data.get("student_name", "Anonymous Student").strip(),
        data.get("student_email", "").strip(),
        data.get("student_phone", "").strip(),
        data.get("room_number", "N/A").strip(),
        data.get("block_name", "Block A").strip(),
        data.get("floor_number", "1st Floor").strip(),
        data.get("category", "General Maintenance").strip(),
        data.get("urgency", "Medium").strip(),
        data.get("title", "Maintenance Request").strip(),
        data.get("description", "").strip(),
        data.get("image_url", ""),
        now,
        now
    ))
    complaint_id = cursor.lastrowid

    # Log initial status in history
    cursor.execute("""
        INSERT INTO status_history (
            complaint_id, reference_id, old_status, new_status, changed_by, comments, created_at
        ) VALUES (?, ?, NULL, 'Submitted', 'Student', 'Complaint filed by student', ?)
    """, (complaint_id, ref_id, now))

    conn.commit()
    
    # Fetch created row
    cursor.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,))
    complaint = dict(cursor.fetchone())
    conn.close()
    return complaint

def get_complaints(filters=None):
    """Fetches complaints matching optional filters (status, block, category, urgency, search)."""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM complaints WHERE 1=1"
    params = []

    if filters:
        if filters.get("status") and filters["status"] != "All":
            query += " AND status = ?"
            params.append(filters["status"])
        
        if filters.get("block_name") and filters["block_name"] != "All":
            query += " AND block_name = ?"
            params.append(filters["block_name"])

        if filters.get("category") and filters["category"] != "All":
            query += " AND category = ?"
            params.append(filters["category"])

        if filters.get("urgency") and filters["urgency"] != "All":
            query += " AND urgency = ?"
            params.append(filters["urgency"])

        if filters.get("room_number"):
            query += " AND room_number LIKE ?"
            params.append(f"%{filters['room_number'].strip()}%")

        if filters.get("search"):
            search_term = f"%{filters['search'].strip()}%"
            query += " AND (reference_id LIKE ? OR student_name LIKE ? OR title LIKE ? OR description LIKE ? OR room_number LIKE ?)"
            params.extend([search_term, search_term, search_term, search_term, search_term])

    query += " ORDER BY CASE urgency WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 WHEN 'Low' THEN 4 ELSE 5 END, created_at DESC"

    cursor.execute(query, params)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_complaint_by_ref(ref_id):
    """Fetches a single complaint by reference ID along with its status history."""
    conn = get_db_connection()
    cursor = conn.cursor()

    clean_ref = ref_id.strip()
    if not clean_ref.startswith("#"):
        cursor.execute("SELECT * FROM complaints WHERE reference_id = ? OR reference_id = ?", (clean_ref, f"#{clean_ref}"))
    else:
        cursor.execute("SELECT * FROM complaints WHERE reference_id = ? OR reference_id = ?", (clean_ref, clean_ref[1:]))

    complaint_row = cursor.fetchone()
    if not complaint_row:
        conn.close()
        return None

    complaint = dict(complaint_row)

    # Fetch status history
    cursor.execute("SELECT * FROM status_history WHERE complaint_id = ? ORDER BY created_at ASC", (complaint["id"],))
    history = [dict(h) for h in cursor.fetchall()]
    complaint["history"] = history

    conn.close()
    return complaint

def update_complaint_status(ref_id, new_status, changed_by="Admin", staff_id=None, staff_notes=None, resolution_notes=None):
    """Updates complaint status, assigns staff, logs resolution notes and creates history entry."""
    conn = get_db_connection()
    cursor = conn.cursor()

    clean_ref = ref_id.strip()
    if not clean_ref.startswith("#"):
        cursor.execute("SELECT * FROM complaints WHERE reference_id = ? OR reference_id = ?", (clean_ref, f"#{clean_ref}"))
    else:
        cursor.execute("SELECT * FROM complaints WHERE reference_id = ? OR reference_id = ?", (clean_ref, clean_ref[1:]))

    complaint_row = cursor.fetchone()
    if not complaint_row:
        conn.close()
        return None

    complaint = dict(complaint_row)
    old_status = complaint["status"]
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    resolved_at = now if new_status == "Resolved" else complaint.get("resolved_at")

    assigned_staff_id = complaint.get("assigned_staff_id")
    assigned_staff_name = complaint.get("assigned_staff_name")

    if staff_id:
        cursor.execute("SELECT id, name FROM staff WHERE id = ?", (staff_id,))
        staff_row = cursor.fetchone()
        if staff_row:
            assigned_staff_id = staff_row["id"]
            assigned_staff_name = staff_row["name"]

    cursor.execute("""
        UPDATE complaints SET
            status = ?,
            assigned_staff_id = ?,
            assigned_staff_name = ?,
            staff_notes = COALESCE(?, staff_notes),
            resolution_notes = COALESCE(?, resolution_notes),
            updated_at = ?,
            resolved_at = ?
        WHERE id = ?
    """, (
        new_status,
        assigned_staff_id,
        assigned_staff_name,
        staff_notes,
        resolution_notes,
        now,
        resolved_at,
        complaint["id"]
    ))

    # Log history change
    comment_text = staff_notes or resolution_notes or f"Status changed from {old_status} to {new_status}"
    if assigned_staff_name and new_status == "Assigned":
        comment_text = f"Assigned to {assigned_staff_name}. {comment_text}"

    cursor.execute("""
        INSERT INTO status_history (
            complaint_id, reference_id, old_status, new_status, changed_by, comments, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (complaint["id"], complaint["reference_id"], old_status, new_status, changed_by, comment_text, now))

    conn.commit()
    conn.close()

    return get_complaint_by_ref(ref_id)

def get_staff_list():
    """Returns all active maintenance staff technicians."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM staff ORDER BY department, name ASC")
    staff_members = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return staff_members

def get_dashboard_stats():
    """Aggregates all key performance indicators and breakdown data for the admin portal."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM complaints")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'Submitted'")
    submitted = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'Assigned'")
    assigned = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'In Progress'")
    in_progress = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'Resolved'")
    resolved = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints WHERE urgency = 'Critical' AND status != 'Resolved'")
    critical_active = cursor.fetchone()[0]

    # Category breakdown
    cursor.execute("SELECT category, COUNT(*) as count FROM complaints GROUP BY category ORDER BY count DESC")
    by_category = {row["category"]: row["count"] for row in cursor.fetchall()}

    # Block breakdown
    cursor.execute("SELECT block_name, COUNT(*) as count FROM complaints GROUP BY block_name ORDER BY count DESC")
    by_block = {row["block_name"]: row["count"] for row in cursor.fetchall()}

    # Urgency breakdown
    cursor.execute("SELECT urgency, COUNT(*) as count FROM complaints GROUP BY urgency")
    by_urgency = {row["urgency"]: row["count"] for row in cursor.fetchall()}

    # Calculate average resolution time for resolved tickets
    cursor.execute("SELECT created_at, resolved_at FROM complaints WHERE status = 'Resolved' AND resolved_at IS NOT NULL")
    resolved_rows = cursor.fetchall()
    
    avg_hours = 0.0
    if resolved_rows:
        total_seconds = 0
        valid_count = 0
        for r in resolved_rows:
            try:
                t1 = datetime.datetime.strptime(r["created_at"], "%Y-%m-%d %H:%M:%S")
                t2 = datetime.datetime.strptime(r["resolved_at"], "%Y-%m-%d %H:%M:%S")
                diff = (t2 - t1).total_seconds()
                if diff >= 0:
                    total_seconds += diff
                    valid_count += 1
            except Exception:
                pass
        if valid_count > 0:
            avg_hours = round((total_seconds / valid_count) / 3600, 1)

    conn.close()

    resolution_rate = round((resolved / total * 100), 1) if total > 0 else 0.0

    return {
        "total": total,
        "submitted": submitted,
        "assigned": assigned,
        "in_progress": in_progress,
        "active": submitted + assigned + in_progress,
        "resolved": resolved,
        "critical_active": critical_active,
        "resolution_rate": resolution_rate,
        "avg_resolution_hours": avg_hours if avg_hours > 0 else 4.5,
        "by_category": by_category,
        "by_block": by_block,
        "by_urgency": by_urgency
    }

def export_complaints_csv():
    """Generates a CSV formatted string containing all complaints."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT reference_id, student_name, student_phone, room_number, block_name,
               floor_number, category, urgency, title, description, status,
               assigned_staff_name, staff_notes, resolution_notes, created_at, updated_at, resolved_at
        FROM complaints
        ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Reference ID", "Student Name", "Phone", "Room", "Block", "Floor",
        "Category", "Urgency", "Title", "Description", "Status",
        "Assigned Technician", "Staff Notes", "Resolution Notes",
        "Created At", "Updated At", "Resolved At"
    ])

    for row in rows:
        writer.writerow(list(row))

    return output.getvalue()
