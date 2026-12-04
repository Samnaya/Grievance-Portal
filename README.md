# Multilingual Public Grievance Portal with AI Verification

**Tagline: File it. Route it. Resolve it.**

A multilingual, AI-assisted public grievance management platform designed to help citizens report civic issues, track complaints and improve coordination between government departments across Kerala.

## Overview

The Multilingual Public Grievance Portal provides a centralized platform for reporting civic issues such as potholes, water supply failures, power outages, garbage accumulation and sewage leaks.

The system automatically routes complaints to the appropriate government departments, verifies uploaded images using Google Cloud Vision API and provides transparent complaint tracking.

Designed to support all 14 districts of Kerala, the platform provides multilingual and voice-based accessibility in English, Hindi and Malayalam.

## Key Features

### 1. Multilingual Complaint Submission
- Supports English, Hindi and Malayalam.
- Enables citizens to submit complaints in their preferred language.
- Uses Django internationalization for multilingual support.

### 2. Automatic Complaint Routing
- Automatically assigns complaints to the appropriate government department based on the selected issue category.
- Uses Django Signals for automated routing.
- Updates complaint status from Pending to Routed without manual sorting.

### 3. AI-Based Image Verification
- Integrates Google Cloud Vision API to analyze uploaded complaint images.
- Checks images for civic relevance and inappropriate content.
- Generates PASS, NEEDS REVIEW or FLAGGED verdicts with confidence information.
- Helps identify irrelevant or suspicious image submissions.

### 4. Voice-Based Complaint Submission
- Uses the Web Speech API for speech-to-text conversion.
- Supports voice input in English, Hindi and Malayalam.
- Saves audio for official playback.

### 5. GPS-Based Location Tracking
- Uses Leaflet.js and OpenStreetMap for interactive maps.
- Captures complaint location information.
- Helps officials identify the geographical location of reported issues.

### 6. Role-Based Access Control

The platform provides three user roles:

- **Citizen Dashboard:** Submit complaints and track their status through a complaint timeline.
- **Department Official Dashboard:** View department-specific complaints, review AI verification results, access maps and update complaint statuses.
- **System Admin Dashboard:** Access system-wide analytics, department workload information and CSV data exports.

### 7. Complaint Tracking and Analytics
- Tracks complaint progress through Pending, Routed, In Progress and Resolved statuses.
- Records status updates and relevant official details.
- Uses Chart.js for district-level and performance visualizations.
- Supports CSV export for complaint data analysis.

## System Workflow

1. **Complaint Filed:** Citizen submits a grievance with description, voice input, GPS location and photo.
2. **Photo Analyzed:** Google Cloud Vision API checks the uploaded image.
3. **AI Decision:** The system generates a PASS, NEEDS REVIEW or FLAGGED verdict.
4. **Complaint Assigned:** Django Signals automatically route the complaint to the appropriate department.
5. **Official Review:** Department officials review complaints and update their status.
6. **Status Tracking:** Citizens track complaint progress, while administrators access system-wide analytics.
7. **Complaint Resolved:** The status is updated to Resolved and the citizen is notified.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django 6.0.3 |
| Frontend | HTML, CSS, Bootstrap 5.3 |
| Database | SQLite |
| AI Image Verification | Google Cloud Vision API |
| Mapping | Leaflet.js, OpenStreetMap |
| Data Visualization | Chart.js |
| Voice Input | Web Speech API |
| Authentication | Django Authentication, Custom User Model |
| Internationalization | Django i18n |
| Deployment Interface | WSGI / ASGI |

## Project Structure

The repository includes:

- `grievances/` – Grievance management application
- `users/` – User management and authentication
- `templates/` – Application templates
- `locale/` – Multilingual translation resources
- `media/` – Uploaded media files
- `project/` – Django project configuration
- `manage.py` – Django management utility
- `requirements.txt` – Python dependencies
- `seed.py` – Database initialization or sample data script

## Installation and Setup

### Prerequisites
- Python
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Samnaya/Grievance-Portal.git
```

### 2. Navigate to the project directory

```bash
cd Grievance-Portal
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API credentials

Configure the required Google Cloud Vision API credentials and application environment settings before running the application.

Do not commit API keys or service account credentials to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application at:

`http://127.0.0.1:8000/`

## Results

The project demonstrates:

- Automatic complaint assignment without manual sorting.
- AI-assisted identification of irrelevant or suspicious image uploads.
- Transparent complaint status tracking.
- Multilingual and voice-based accessibility.
- GPS-based complaint visualization.
- Department-level dashboards and state-wide analytics.
- CSV export for complaint data analysis.

## Future Enhancements

- OTP-based login and Aadhaar / DigiLocker verification.
- Dedicated mobile application.
- Weekly reports and notifications.
- Complaint rating system.
- Live status updates and enhanced transparency.

## Project Team

**Team ID:** NG_CP_Team_4163

Developed as part of the Next Gen Employability Program – Full Stack Web Development with AI Tools.

- K S Samnaya
- Lakshmi Vijayakumar
- Gopika G Nair

**Institution:** Vidya Academy of Science and Technology, Kerala.
