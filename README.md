# 🏥 MedFlare — Digital Healthcare & Hospitality Application

<div align="center">

**A Centralized Digital Healthcare Platform Connecting Hospitals, Doctors, Patients & Pharmacies**

Built with ❤️ using Django • Powered by Gemini AI

</div>

---

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Usage Guide](#usage-guide)
- [Roles & Credentials](#roles--credentials)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)
- [Future Implementations](#future-implementations)

---

## 🌟 Overview

**MedFlare** is a production-grade, centralized digital healthcare system where patient data can be accessed from any registered hospital. Using a unique **Aadhar Number** as the universal patient identifier, MedFlare enables seamless healthcare delivery across multiple hospitals.

The system integrates **Google Gemini AI** for real-time doctor-patient conversation analysis, automatic problem detection, and intelligent prescription generation.

---

## ✨ Features

### 🏥 Multi-Hospital Centralized System
- Unified patient database accessible across all registered hospitals
- Aadhar-based unique patient identification
- Real-time data synchronization

### 👨‍⚕️ Doctor Module
- **Patient Lookup**: Instantly access patient info via Aadhar number
- **AI-Powered Consultation**: Real-time speech-to-text using Web Speech API + Gemini AI analysis
- **Auto Problem Detection**: AI identifies 4-5 precise problem statements from doctor-patient conversations
- **Medicine Prescription**: Search, select medicines with timing (Morning/Afternoon/Night) & food relation (Before/After)
- **Prescription Generation**: Auto-save to patient account, printable/downloadable

### 👤 Patient Module
- **Online Appointment Booking**: Select hospital → doctor → available time slots
- **Health Records**: Complete medical history, prescriptions, and diagnosis reports
- **Appointment Management**: View, track, and cancel appointments
- **Profile Management**: Update personal and medical information

### 🛎️ Receptionist/Clerk Module
- **Walk-in Booking**: Register walk-in patients by Aadhar number
- **Online Verification**: Verify and confirm online bookings
- **Patient Queue**: Real-time queue management

### 💊 Pharmacist Module
- **Stock Management**: Real-time inventory tracking with low-stock alerts
- **Aadhar-Based Dispensing**: Look up patient prescriptions by Aadhar number
- **Automated Billing**: Generate bills with payment method selection and discounts
- **Analytics**: Most sold drugs, revenue tracking

### 📊 Health Officer Module
- **Hospital Analytics**: Complete overview of all hospitals, doctors, patients
- **Drill-Down Access**: Click any hospital to view doctors, staff, patient data
- **Pharmacy Analytics**: Drug sales, patient lists, revenue per pharmacy

### 🤖 AI Integration (Gemini)
- Multi-language real-time speech recognition (English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati)
- Automatic problem statement generation (4-5 precise points)
- Diagnosis summary with severity assessment
- Medicine suggestion based on conditions

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Django 5+** | Web Framework |
| **SQLite3** | Database |
| **Google Gemini AI** | Conversation Analysis |
| **Web Speech API** | Real-time Speech Recognition |
| **Vanilla CSS** | Premium Dark Theme UI |
| **JavaScript** | Dynamic Frontend Interactions |

---

## 🚀 Installation

### Prerequisites
- Python 3.10+
- pip

### Steps

```bash
# 1. Clone or navigate to the project
cd /path/to/Koushik

# 2. Create virtual environment
python -m venv env

# 3. Activate virtual environment
# macOS/Linux:
source env/bin/activate
# Windows:
env\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Navigate to project
cd medical

# 6. Run migrations
python manage.py makemigrations medflare
python manage.py migrate

# 7. Seed sample data
python manage.py seed_data

# 8. Run the development server
python manage.py runserver

# 9. Open browser: http://127.0.0.1:8000
```

---

## 📖 Usage Guide

### 1. Landing Page
Visit `http://127.0.0.1:8000` to see the public landing page. From here, patients can register or any user can sign in.

### 2. Patient Journey
1. **Register** with personal info + Aadhar number
2. **Book Appointment**: Select hospital → doctor → date → available time slot
3. **Visit Hospital**: Receptionist verifies and confirms
4. **Consultation**: Doctor enters Aadhar, reviews history, and consults with AI assistance
5. **Prescription**: Auto-saved to patient's account, downloadable/printable
6. **Pharmacy**: Pharmacist dispenses medicine using Aadhar lookup

### 3. Doctor Workflow
1. View dashboard with today's appointments
2. Click **Consult** on an appointment
3. Select language, click **Record** to capture conversation
4. Click **Analyze with AI** for automatic diagnosis
5. Search and add medicines with timing/food relation
6. Click **Generate Prescription** to save and print

### 4. Receptionist Workflow
1. **Walk-in**: Enter patient Aadhar → Select doctor → Create appointment
2. **Verify**: Confirm online bookings when patients arrive
3. **Queue**: Monitor real-time patient queue

### 5. Pharmacist Workflow
1. Enter patient Aadhar → View pending prescriptions
2. Select prescription → Choose payment method
3. Click **Process Bill** → Auto stock update + billing

### 6. Health Officer
1. View system-wide analytics on the dashboard
2. Click any hospital for detailed doctor/staff/patient breakdown
3. Click any pharmacy for drug sales and revenue data

---

## 🔑 Roles & Credentials

After running `python manage.py seed_data`, use these credentials:

| Role | Username | Password |
|------|----------|----------|
| **Admin** | admin | admin123 |
| **Doctor** | dr_sharma | doctor123 |
| **Patient** | patient_rahul | patient123 |
| **Receptionist** | receptionist_1 | reception123 |
| **Pharmacist** | pharmacist_1 | pharma123 |
| **Health Officer** | officer_1 | officer123 |

---

## 📁 Project Structure

```
Koushik/
├── medical/                          # Django Project Root
│   ├── medical/                      # Project Configuration
│   │   ├── settings.py               # Settings with Gemini API key
│   │   ├── urls.py                   # Root URL config
│   │   └── wsgi.py
│   ├── medflare/                     # Main Application
│   │   ├── models.py                 # 12+ data models
│   │   ├── views.py                  # 30+ views for all roles
│   │   ├── forms.py                  # Form classes
│   │   ├── urls.py                   # App URL routing
│   │   ├── admin.py                  # Admin configuration
│   │   ├── decorators.py             # Role-based access control
│   │   ├── utils.py                  # Gemini AI integration
│   │   ├── context_processors.py     # Template context
│   │   ├── templates/medflare/       # 28+ HTML templates
│   │   │   ├── base.html             # Base layout with sidebar
│   │   │   ├── landing.html          # Public landing page
│   │   │   ├── login.html / register.html
│   │   │   ├── doctor/               # Doctor templates (5)
│   │   │   ├── patient/              # Patient templates (5)
│   │   │   ├── receptionist/         # Receptionist templates (4)
│   │   │   ├── pharmacist/           # Pharmacist templates (4)
│   │   │   ├── officer/              # Officer templates (5)
│   │   │   └── prescription_*.html   # Shared prescription views
│   │   ├── static/medflare/css/      # Premium CSS design system
│   │   ├── templatetags/             # Custom template filters
│   │   └── management/commands/      # Seed data command
│   ├── media/                        # User uploads
│   └── db.sqlite3                    # SQLite database
├── requirements.txt                  # Python dependencies
├── README.md                         # This file
└── env/                              # Virtual environment
```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/doctors/?hospital_id=X` | GET | Get doctors by hospital |
| `/api/slots/?doctor_id=X&date=Y` | GET | Available time slots |
| `/api/medicines/?q=X` | GET | Search medicines |
| `/api/patient-lookup/?aadhar=X` | GET | Lookup patient by Aadhar |
| `/api/ai-analyze/` | POST | AI conversation analysis |
| `/api/save-prescription/` | POST | Save prescription |
| `/api/process-bill/` | POST | Process pharmacy bill |

---

## 🔮 Future Implementations

- [ ] **WebSocket Integration**: Real-time notifications and live queue updates
- [ ] **Video Consultation**: Telemedicine with integrated AI analysis
- [ ] **Lab Reports**: Integration with diagnostic centers
- [ ] **Insurance Claims**: Automated insurance verification and claim processing
- [ ] **Multi-tenant Architecture**: Hospital-specific subdomains and branding
- [ ] **Mobile App**: React Native / Flutter companion app
- [ ] **SMS/Email Notifications**: Appointment reminders and prescription alerts
- [ ] **Advanced Analytics**: ML-based disease prediction and trend analysis
- [ ] **E-Pharmacy**: Online medicine ordering and delivery integration
- [ ] **ABHA Integration**: Ayushman Bharat Health Account integration
- [ ] **Blockchain**: Immutable patient health records
- [ ] **IoT Integration**: Real-time vitals monitoring from medical devices
- [ ] **Multi-language UI**: Complete UI translation support
- [ ] **Payment Gateway**: Razorpay/Paytm integration for online payments
- [ ] **Report Generation**: PDF reports with charts for health officers

---

## 📄 License

This project is developed for healthcare digitalization and educational purposes.

---

<div align="center">

**Built with ❤️ by MedFlare Team**

🏥 Transforming Healthcare, One Click at a Time

</div>
