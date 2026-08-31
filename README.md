# 🏢 HostelFix — Smart Campus & Hostel Issue Tracking System

[![Python](https://img.shields.io/badge/Python-3.14-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Backend-Flask%20%7C%20REST%20APIs-emerald.svg)](https://flask.palletsprojects.com/)
[![Database](https://img.shields.io/badge/Database-SQLite3-orange.svg)](https://www.sqlite.org/)
[![UI](https://img.shields.io/badge/Frontend-TailwindCSS%20%7C%20Chart.js-indigo.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-100%25%20Passing-brightgreen.svg)](file:///C:/Users/Balapragalyan%20M/.gemini/antigravity/scratch/hostelfix/test_hostelfix.py)

**HostelFix** is a centralized, real-time issue tracking and maintenance management portal built for university and college hostels. It replaces slow manual logbooks and informal chat messages with an automated digital workflow: students file categorized complaints, receive an instant unique Reference ID (e.g. `#HST-1042`), track progress along a 4-step pipeline in real time, and hostel wardens triage issues, dispatch technicians, and monitor resolution analytics from a unified command center.

---

## 🎯 Problem Solved

Hostel residents frequently encounter infrastructure and facility maintenance bottlenecks—such as broken electrical sockets, plumbing leaks, delayed carpentry repairs, and Wi-Fi access point downtime. 

Traditional reporting methods (physical registers or WhatsApp groups) cause:
- ❌ Lost and untracked complaints.
- ❌ Zero visibility for students regarding technician assignment or estimated completion.
- ❌ Lack of accountability and delayed resolution times.
- ❌ No institutional data to identify recurring facility breakdowns.

**HostelFix** solves this by providing complete transparency, automated ticket lifecycles, and operational oversight.

---

## ✨ Core Functional Modules

### 1. 📝 Student Complaint Submission
* **Visual Categorization:** 6 primary issue categories with custom iconography:
  - ⚡ **Electricity:** Sockets, lighting, ceiling fan motor, MCB tripping.
  - 🚰 **Plumbing:** Taps, flush valves, geyser leaks, water flow.
  - 🪑 **Carpentry & Furniture:** Study desks, bed frames, wardrobe locks.
  - 📶 **Internet & Wi-Fi:** Room LAN ports, corridor router downtime, signal loss.
  - 🧹 **Cleaning & Sanitation:** Corridor dustbins, washroom hygiene, disinfection.
  - 🔧 **General Maintenance:** Windows, door hinges, masonry, pest control.
* **Campus Location Hierarchy:** Selection for Hostel Block (e.g., *Block A Ramanujan*, *Block B Aryabhata*, *Girls Hostel G1/G2*), Floor, and Room Number.
* **Urgency Levels:** `Low`, `Medium` (24–48h), `High` (12–24h), and `Critical / Emergency` (instant dispatch).
* **Automated Ticket Reference:** Generates a unique `#HST-XXXX` reference code immediately on submission with 1-click clipboard copy.

### 2. 🔍 Real-Time Ticket Tracker & Status Pipeline
* **4-Stage Visual Progress Pipeline:**
  $$\text{Submitted} \longrightarrow \text{Assigned} \longrightarrow \text{In Progress} \longrightarrow \text{Resolved}$$
* **Live Stepper & Stage Timestamps:** Visual stepper showing completed stages, current active pulse, and pending milestones.
* **Technician Assignment Profile:** Displays the assigned technician's name, trade specialization, contact number, and work notes.
* **Audit Trail / Resolution Log:** Chronological history of every status transition with warden and technician remarks.

### 3. 📋 My Complaints (Resident Drawer)
* Resident history overview listing tickets submitted for a specific room or student.
* Color-coded status badges and 1-click "View Full Pipeline" tracking.

### 4. 🛡️ Warden & Admin Operations Command Center
* **KPI Metrics Strip:**
  - Total Logged Tickets
  - Submitted (Awaiting triage)
  - Assigned (Technician allocated)
  - In Progress (Active on-site repairs)
  - Resolved & Overall Resolution Rate (%)
  - Critical Active Alerts
* **Interactive Visual Analytics:**
  - **Category Breakdown Chart:** Doughnut chart powered by Chart.js.
  - **Hostel Building Distribution:** Bar chart comparing complaint volumes across hostel blocks.
* **Filterable Complaint Feed Table:**
  - Live search by Reference ID, Student Name, Room, or Title.
  - Multi-column filters for Status, Block, Category, and Urgency.
* **Quick Action Modal:**
  - Change status along the 4-stage pipeline.
  - Assign technician from campus maintenance staff roster.
  - Record internal technician notes and public student resolution notes.
* **Data Tools:**
  - 📥 **Export to CSV:** Download full complaint logs with timestamps and resolution notes.
  - 🔄 **Reset Demo Data:** Instant 1-click reset to populated realistic sample complaints.

---

## 🏗️ Technical Architecture

```
hostelfix/
│
├── app.py                 # Flask REST API server & web application
├── database.py            # SQLite database schema, CRUD operations & metrics aggregation
├── seed_data.py           # Pre-populated realistic sample complaints & staff roster
├── run.py                 # Easy startup launcher script
├── test_hostelfix.py      # Automated unittest suite (8 test cases)
│
├── templates/
│   └── index.html         # Responsive Single Page Application (Student + Admin)
│
└── static/
    ├── css/
    │   └── styles.css     # Custom UI styles, timeline stepper & badge themes
    └── js/
        └── app.js         # Frontend controller, Chart.js integrations & API handlers
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14)
- Flask & Flask-CORS

### 2. Install Dependencies
```bash
pip install flask flask-cors
```

### 3. Run the Application
```bash
python run.py
```

### 4. Access the Web Portal
Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 📡 REST API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/complaints` | Submit a new complaint & generate `#HST-XXXX` reference ID |
| `GET` | `/api/complaints` | Fetch complaints with optional filters (`?status=`, `?block_name=`, `?category=`, `?urgency=`, `?search=`, `?room_number=`) |
| `GET` | `/api/complaints/<ref_id>` | Track single complaint with full 4-stage audit history |
| `PATCH` | `/api/complaints/<ref_id>/status` | Update status (`Submitted`, `Assigned`, `In Progress`, `Resolved`), assign staff, and log notes |
| `GET` | `/api/stats` | Aggregate dashboard KPI metrics and category/block distributions |
| `GET` | `/api/staff` | Roster of campus maintenance staff and contact numbers |
| `POST` | `/api/seed` | Reset and re-populate sample demonstration dataset |
| `GET` | `/api/export` | Download complaint records as a CSV file |

---

## 🧪 Running Automated Tests

Run the included test suite to verify all REST endpoints, status transitions, and data integrity:

```bash
python -m unittest test_hostelfix.py -v
```

**Test Coverage:**
- `test_01_index_page`: Verifies HTML landing page rendering.
- `test_02_create_complaint`: Validates ticket creation & `#HST-XXXX` format.
- `test_03_track_complaint`: Tests real-time ticket lookup & audit history.
- `test_04_status_pipeline_transitions`: Tests full transition sequence (`Submitted` ➔ `Assigned` ➔ `In Progress` ➔ `Resolved`).
- `test_05_complaint_filters`: Tests multi-criteria search and filter queries.
- `test_06_dashboard_stats`: Verifies KPI aggregations and chart metrics.
- `test_07_staff_roster`: Tests maintenance technician roster retrieval.
- `test_08_csv_export`: Tests CSV spreadsheet generation.

---

## 🎬 Hackathon Demo Script

1. **Submit Ticket:** On the **New Ticket** tab, select **Electricity ⚡**, pick **Block B (Aryabhata)**, Room **304**, Priority **High**, and submit. Note down the generated reference ID (e.g. `#HST-1049`).
2. **Track Ticket:** Switch to **Track Ticket** or click **Track Ticket Now**. See the ticket in stage 1 (`Submitted`).
3. **Warden Management:** Open the **Warden Portal** tab. Observe the KPI cards and charts update. In the table, click **Manage** next to the newly created ticket.
4. **Assign & Advance:** Assign technician *Suresh Kumar*, change status to `Assigned` ➔ `In Progress` ➔ `Resolved` with resolution notes.
5. **Real-Time Verification:** Return to the **Track Ticket** tab to view the updated 4-stage pipeline with technician details and resolution summary!
