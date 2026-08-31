"""
HostelFix - Mock / Seed Data Generator
Pre-populates staff roster and realistic hostel complaints across blocks and categories.
"""

import datetime
from database import get_db_connection, init_db

STAFF_ROSTER = [
    {"name": "Suresh Kumar", "department": "Electricity", "phone": "+91 98451 23001", "email": "suresh.elec@hostel.edu"},
    {"name": "Ramesh Patel", "department": "Plumbing", "phone": "+91 98451 23002", "email": "ramesh.plumb@hostel.edu"},
    {"name": "John Fernandes", "department": "Carpentry & Furniture", "phone": "+91 98451 23003", "email": "john.carp@hostel.edu"},
    {"name": "David Alva", "department": "Internet & Wi-Fi", "phone": "+91 98451 23004", "email": "david.it@hostel.edu"},
    {"name": "Lakshmi Narayanan", "department": "Cleaning & Sanitation", "phone": "+91 98451 23005", "email": "lakshmi.clean@hostel.edu"},
    {"name": "Vikram Singh", "department": "General Maintenance", "phone": "+91 98451 23006", "email": "vikram.maint@hostel.edu"}
]

SAMPLE_COMPLAINTS = [
    {
        "reference_id": "#HST-1042",
        "student_name": "Aarav Sharma",
        "student_email": "aarav.s@student.edu",
        "student_phone": "+91 98765 43210",
        "room_number": "304",
        "block_name": "Block B (Aryabhata)",
        "floor_number": "3rd Floor",
        "category": "Plumbing",
        "urgency": "High",
        "title": "Severe bathroom geyser leakage",
        "description": "The bathroom geyser valve has developed a steady leak that is causing water to accumulate on the floor. Risk of slippery tiles.",
        "status": "In Progress",
        "assigned_staff_name": "Ramesh Patel",
        "staff_notes": "Technician inspected the valve gasket. Replacement valve fetched from store. Repairing now.",
        "resolution_notes": "",
        "created_delta_hours": 8,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Complaint filed by Aarav Sharma", "delta_hours": 8},
            {"old_status": "Submitted", "new_status": "Assigned", "changed_by": "Chief Warden", "comments": "Assigned to Ramesh Patel for urgent inspection.", "delta_hours": 6},
            {"old_status": "Assigned", "new_status": "In Progress", "changed_by": "Ramesh Patel", "comments": "On site. Replacing leaking valve gasket.", "delta_hours": 2}
        ]
    },
    {
        "reference_id": "#HST-1043",
        "student_name": "Priya Varma",
        "student_email": "priya.v@student.edu",
        "student_phone": "+91 98765 43211",
        "room_number": "215",
        "block_name": "Girls Hostel (G1)",
        "floor_number": "2nd Floor",
        "category": "Internet & Wi-Fi",
        "urgency": "Critical",
        "title": "Corridor Wi-Fi access point dead",
        "description": "The entire East wing 2nd floor access point has no power LED. Midterm exam submissions are due tonight.",
        "status": "Assigned",
        "assigned_staff_name": "David Alva",
        "staff_notes": "PoE switch port being reset in central rack.",
        "resolution_notes": "",
        "created_delta_hours": 3,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Urgent complaint filed by Priya Varma", "delta_hours": 3},
            {"old_status": "Submitted", "new_status": "Assigned", "changed_by": "Hostel Warden", "comments": "Assigned to David Alva (IT Support)", "delta_hours": 1}
        ]
    },
    {
        "reference_id": "#HST-1044",
        "student_name": "Rohan Gupta",
        "student_email": "rohan.g@student.edu",
        "student_phone": "+91 98765 43212",
        "room_number": "112",
        "block_name": "Block C (Sarabhai)",
        "floor_number": "1st Floor",
        "category": "Carpentry & Furniture",
        "urgency": "Medium",
        "title": "Study table drawer slider stuck",
        "description": "The middle drawer of the wooden study table is stuck and cannot be opened without jamming the wood.",
        "status": "Submitted",
        "assigned_staff_name": None,
        "staff_notes": None,
        "resolution_notes": "",
        "created_delta_hours": 5,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Complaint registered by student", "delta_hours": 5}
        ]
    },
    {
        "reference_id": "#HST-1045",
        "student_name": "Kavita Reddy",
        "student_email": "kavita.r@student.edu",
        "student_phone": "+91 98765 43213",
        "room_number": "402",
        "block_name": "Block D (Kalpana Chawla)",
        "floor_number": "4th Floor",
        "category": "Electricity",
        "urgency": "Critical",
        "title": "MCB switch tripping continuously with burning smell",
        "description": "Whenever the study lamps are switched on, the room circuit breaker trips immediately with slight burning smell near the distribution box.",
        "status": "In Progress",
        "assigned_staff_name": "Suresh Kumar",
        "staff_notes": "Main breaker isolated for safety. Rewiring short circuit in neutral line.",
        "resolution_notes": "",
        "created_delta_hours": 12,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "High priority emergency complaint registered", "delta_hours": 12},
            {"old_status": "Submitted", "new_status": "Assigned", "changed_by": "Warden Office", "comments": "Assigned to Suresh Kumar (Senior Electrician)", "delta_hours": 11},
            {"old_status": "Assigned", "new_status": "In Progress", "changed_by": "Suresh Kumar", "comments": "Isolated MCB panel. Replacing burned terminal lug.", "delta_hours": 4}
        ]
    },
    {
        "reference_id": "#HST-1046",
        "student_name": "Aditya Menon",
        "student_email": "aditya.m@student.edu",
        "student_phone": "+91 98765 43214",
        "room_number": "205",
        "block_name": "Block A (Ramanujan)",
        "floor_number": "2nd Floor",
        "category": "Cleaning & Sanitation",
        "urgency": "Low",
        "title": "Corridor trash bin overflow and cleaning request",
        "description": "The recycling and waste bins at the end of the 2nd floor hallway are overflowing and need clearing and disinfection.",
        "status": "Resolved",
        "assigned_staff_name": "Lakshmi Narayanan",
        "staff_notes": "Floor sweep and disinfection completed.",
        "resolution_notes": "Bins emptied, fresh liners installed, and floor sanitized with phenyl spray.",
        "created_delta_hours": 24,
        "resolved_delta_hours": 18,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Complaint submitted", "delta_hours": 24},
            {"old_status": "Submitted", "new_status": "Assigned", "changed_by": "Housekeeping Supervisor", "comments": "Assigned to Lakshmi Narayanan", "delta_hours": 22},
            {"old_status": "Assigned", "new_status": "In Progress", "changed_by": "Lakshmi Narayanan", "comments": "Sanitation round started", "delta_hours": 20},
            {"old_status": "In Progress", "new_status": "Resolved", "changed_by": "Lakshmi Narayanan", "comments": "Task completed and verified by floor representative", "delta_hours": 18}
        ]
    },
    {
        "reference_id": "#HST-1047",
        "student_name": "Ananya Joshi",
        "student_email": "ananya.j@student.edu",
        "student_phone": "+91 98765 43215",
        "room_number": "108",
        "block_name": "Girls Hostel (G2)",
        "floor_number": "1st Floor",
        "category": "General Maintenance",
        "urgency": "Medium",
        "title": "Balcony glass sliding door lock defective",
        "description": "The latch on the balcony sliding glass door does not engage securely from the inside, leaving the door unlocked.",
        "status": "Resolved",
        "assigned_staff_name": "Vikram Singh",
        "staff_notes": "Replaced worn out mortise latch mechanism.",
        "resolution_notes": "Installed new heavy-duty brass lock cylinder and tested latch operation with student.",
        "created_delta_hours": 48,
        "resolved_delta_hours": 36,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Complaint submitted", "delta_hours": 48},
            {"old_status": "Submitted", "new_status": "Assigned", "changed_by": "Warden", "comments": "Assigned to Vikram Singh", "delta_hours": 44},
            {"old_status": "Assigned", "new_status": "In Progress", "changed_by": "Vikram Singh", "comments": "Procured lock assembly from store", "delta_hours": 40},
            {"old_status": "In Progress", "new_status": "Resolved", "changed_by": "Vikram Singh", "comments": "Lock replaced and verified", "delta_hours": 36}
        ]
    },
    {
        "reference_id": "#HST-1048",
        "student_name": "Tanmay Deshmukh",
        "student_email": "tanmay.d@student.edu",
        "student_phone": "+91 98765 43216",
        "room_number": "318",
        "block_name": "Block A (Ramanujan)",
        "floor_number": "3rd Floor",
        "category": "Electricity",
        "urgency": "Medium",
        "title": "Ceiling fan making squeaking noise at speed 3",
        "description": "The ceiling fan motor has a dry bearing or loose clamp that generates loud screeching sounds at normal speeds.",
        "status": "Submitted",
        "assigned_staff_name": None,
        "staff_notes": None,
        "resolution_notes": "",
        "created_delta_hours": 2,
        "history": [
            {"old_status": None, "new_status": "Submitted", "changed_by": "Student", "comments": "Complaint submitted", "delta_hours": 2}
        ]
    }
]

def seed_database(force=False):
    """Populates staff roster and sample complaints safely."""
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM staff")
    staff_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM complaints")
    complaints_count = cursor.fetchone()[0]

    if force or complaints_count == 0 or staff_count == 0:
        # Delete children first to respect foreign keys
        cursor.execute("DELETE FROM status_history")
        cursor.execute("DELETE FROM complaints")
        cursor.execute("DELETE FROM staff")

        for staff in STAFF_ROSTER:
            cursor.execute("""
                INSERT INTO staff (name, department, phone, email, status)
                VALUES (?, ?, ?, ?, 'Available')
            """, (staff["name"], staff["department"], staff["phone"], staff["email"]))
        
        now = datetime.datetime.now()

        for comp in SAMPLE_COMPLAINTS:
            created_at = (now - datetime.timedelta(hours=comp["created_delta_hours"])).strftime("%Y-%m-%d %H:%M:%S")
            resolved_at = None
            if "resolved_delta_hours" in comp:
                resolved_at = (now - datetime.timedelta(hours=comp["resolved_delta_hours"])).strftime("%Y-%m-%d %H:%M:%S")

            staff_id = None
            if comp.get("assigned_staff_name"):
                cursor.execute("SELECT id FROM staff WHERE name = ?", (comp["assigned_staff_name"],))
                row = cursor.fetchone()
                if row:
                    staff_id = row["id"]

            cursor.execute("""
                INSERT INTO complaints (
                    reference_id, student_name, student_email, student_phone,
                    room_number, block_name, floor_number, category, urgency,
                    title, description, status, assigned_staff_id, assigned_staff_name,
                    staff_notes, resolution_notes, created_at, updated_at, resolved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                comp["reference_id"], comp["student_name"], comp["student_email"], comp["student_phone"],
                comp["room_number"], comp["block_name"], comp["floor_number"], comp["category"],
                comp["urgency"], comp["title"], comp["description"], comp["status"],
                staff_id, comp["assigned_staff_name"], comp.get("staff_notes"), comp.get("resolution_notes"),
                created_at, resolved_at or created_at, resolved_at
            ))
            comp_id = cursor.lastrowid

            for hist in comp.get("history", []):
                hist_time = (now - datetime.timedelta(hours=hist["delta_hours"])).strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute("""
                    INSERT INTO status_history (
                        complaint_id, reference_id, old_status, new_status, changed_by, comments, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (comp_id, comp["reference_id"], hist.get("old_status"), hist["new_status"], hist["changed_by"], hist["comments"], hist_time))

        conn.commit()

    conn.close()

if __name__ == "__main__":
    seed_database(force=True)
    print("Database seeding completed successfully.")
