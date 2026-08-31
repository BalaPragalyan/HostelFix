"""
HostelFix - Automated Test Suite
Tests all REST endpoints, status lifecycle transitions, search filters, and metrics calculations.
"""

import unittest
import json
import os
import sys
import urllib.parse

# Set directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app import app
from database import init_db, get_staff_list
from seed_data import seed_database

class HostelFixTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        seed_database(force=True)

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_01_index_page(self):
        """Test home page loads successfully."""
        response = self.app.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"HostelFix", response.data)

    def test_02_create_complaint(self):
        """Test complaint submission & #HST-XXXX reference ID generation."""
        payload = {
            "title": "Study table light socket not working",
            "description": "The wall socket next to bed B sparked and no longer provides power.",
            "category": "Electricity",
            "block_name": "Block B (Aryabhata)",
            "floor_number": "3rd Floor",
            "room_number": "304",
            "urgency": "High",
            "student_name": "Rohan Deshmukh",
            "student_phone": "+91 98450 11223",
            "student_email": "rohan.d@student.edu"
        }
        response = self.app.post(
            "/api/complaints",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data.decode("utf-8"))
        self.assertTrue(data["success"])
        self.assertIn("reference_id", data["data"])
        self.assertTrue(data["data"]["reference_id"].startswith("#HST-"))
        self.assertEqual(data["data"]["status"], "Submitted")

    def test_03_track_complaint(self):
        """Test complaint lookup by reference ID."""
        # Use seeded complaint
        response = self.app.get(f"/api/complaints/{urllib.parse.quote('#HST-1042')}")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode("utf-8"))
        self.assertTrue(data["success"])
        self.assertEqual(data["data"]["reference_id"], "#HST-1042")
        self.assertIn("history", data["data"])
        self.assertGreaterEqual(len(data["data"]["history"]), 1)

    def test_04_status_pipeline_transitions(self):
        """Test status transitions: Submitted -> Assigned -> In Progress -> Resolved."""
        # 1. Create fresh ticket
        create_resp = self.app.post(
            "/api/complaints",
            data=json.dumps({
                "title": "Corridor window latch broken",
                "description": "Window bangs loudly in the wind.",
                "category": "Carpentry & Furniture",
                "block_name": "Block A (Ramanujan)",
                "room_number": "101",
                "urgency": "Medium"
            }),
            content_type="application/json"
        )
        ticket = json.loads(create_resp.data.decode("utf-8"))["data"]
        ref_id = ticket["reference_id"]
        encoded_ref = urllib.parse.quote(ref_id)

        # Get valid staff member
        staff_members = get_staff_list()
        self.assertGreater(len(staff_members), 0)
        target_staff = staff_members[0]

        # 2. Update to Assigned
        assign_resp = self.app.patch(
            f"/api/complaints/{encoded_ref}/status",
            data=json.dumps({
                "status": "Assigned",
                "staff_id": target_staff["id"],
                "staff_notes": f"Assigned to {target_staff['name']} for window inspection."
            }),
            content_type="application/json"
        )
        self.assertEqual(assign_resp.status_code, 200)
        data = json.loads(assign_resp.data.decode("utf-8"))["data"]
        self.assertEqual(data["status"], "Assigned")
        self.assertEqual(data["assigned_staff_name"], target_staff["name"])

        # 3. Update to In Progress
        progress_resp = self.app.patch(
            f"/api/complaints/{encoded_ref}/status",
            data=json.dumps({
                "status": "In Progress",
                "staff_notes": "Procured brass screws and hinges. Replacing latch."
            }),
            content_type="application/json"
        )
        self.assertEqual(progress_resp.status_code, 200)
        self.assertEqual(json.loads(progress_resp.data.decode("utf-8"))["data"]["status"], "In Progress")

        # 4. Update to Resolved
        resolve_resp = self.app.patch(
            f"/api/complaints/{encoded_ref}/status",
            data=json.dumps({
                "status": "Resolved",
                "resolution_notes": "Window latch replaced and tested securely."
            }),
            content_type="application/json"
        )
        self.assertEqual(resolve_resp.status_code, 200)
        resolved_ticket = json.loads(resolve_resp.data.decode("utf-8"))["data"]
        self.assertEqual(resolved_ticket["status"], "Resolved")
        self.assertIsNotNone(resolved_ticket["resolved_at"])

        # 5. Check history audit log
        track_resp = self.app.get(f"/api/complaints/{encoded_ref}")
        history = json.loads(track_resp.data.decode("utf-8"))["data"]["history"]
        self.assertEqual(len(history), 4) # Submitted -> Assigned -> In Progress -> Resolved

    def test_05_complaint_filters(self):
        """Test filtering by status, category, block, and search query."""
        # Filter by status
        resp = self.app.get("/api/complaints?status=Resolved")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data.decode("utf-8"))["data"]
        for c in data:
            self.assertEqual(c["status"], "Resolved")

        # Filter by category
        resp = self.app.get("/api/complaints?category=Plumbing")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data.decode("utf-8"))["data"]
        for c in data:
            self.assertEqual(c["category"], "Plumbing")

        # Search query
        resp = self.app.get("/api/complaints?search=geyser")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data.decode("utf-8"))["data"]
        self.assertGreaterEqual(len(data), 1)

    def test_06_dashboard_stats(self):
        """Test KPI stats and chart data aggregation."""
        resp = self.app.get("/api/stats")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data.decode("utf-8"))["data"]
        self.assertIn("total", data)
        self.assertIn("resolution_rate", data)
        self.assertIn("by_category", data)
        self.assertIn("by_block", data)
        self.assertGreater(data["total"], 0)

    def test_07_staff_roster(self):
        """Test staff endpoint."""
        resp = self.app.get("/api/staff")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data.decode("utf-8"))["data"]
        self.assertGreaterEqual(len(data), 5)

    def test_08_csv_export(self):
        """Test CSV download endpoint."""
        resp = self.app.get("/api/export")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "text/csv")
        self.assertIn(b"Reference ID,Student Name", resp.data)

if __name__ == "__main__":
    unittest.main()
