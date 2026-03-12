from django.urls import path
from . import views

app_name = 'medflare'

urlpatterns = [
    # Public
    path('', views.landing_page, name='landing'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Doctor
    path('doctor/consult/<str:appointment_id>/', views.doctor_consult, name='doctor_consult'),
    path('doctor/lookup/', views.doctor_lookup_patient, name='doctor_lookup'),
    path('doctor/appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('doctor/patients/', views.doctor_patients, name='doctor_patients'),

    # Patient
    path('patient/book/', views.patient_book_appointment, name='patient_book'),
    path('patient/appointments/', views.patient_appointments, name='patient_appointments'),
    path('patient/records/', views.patient_health_records, name='patient_health_records'),
    path('patient/profile/', views.patient_profile, name='patient_profile'),
    path('patient/cancel/<str:appointment_id>/', views.patient_cancel_appointment, name='patient_cancel'),

    # Receptionist
    path('receptionist/walkin/', views.receptionist_walkin, name='receptionist_walkin'),
    path('receptionist/verify/', views.receptionist_verify, name='receptionist_verify'),
    path('receptionist/confirm/<str:appointment_id>/', views.receptionist_confirm_appointment, name='receptionist_confirm'),
    path('receptionist/queue/', views.receptionist_queue, name='receptionist_queue'),

    # Pharmacist
    path('pharmacist/dispense/', views.pharmacist_dispense, name='pharmacist_dispense'),
    path('pharmacist/stock/', views.pharmacist_stock, name='pharmacist_stock'),
    path('pharmacist/bills/', views.pharmacist_bills, name='pharmacist_bills'),

    # Health Officer
    path('officer/hospital/<int:hospital_id>/', views.officer_hospital_detail, name='officer_hospital_detail'),
    path('officer/pharmacy/<int:pharmacy_id>/', views.officer_pharmacy_detail, name='officer_pharmacy_detail'),
    path('officer/doctors/', views.officer_doctors, name='officer_doctors'),
    path('officer/patients/', views.officer_patients, name='officer_patients'),

    # Prescription
    path('prescription/<str:prescription_id>/', views.view_prescription, name='view_prescription'),
    path('prescription/<str:prescription_id>/print/', views.prescription_print, name='prescription_print'),

    # APIs
    path('api/doctors/', views.api_get_doctors, name='api_doctors'),
    path('api/slots/', views.api_get_slots, name='api_slots'),
    path('api/medicines/', views.api_search_medicines, name='api_medicines'),
    path('api/patient-lookup/', views.api_patient_lookup, name='api_patient_lookup'),
    path('api/ai-analyze/', views.ai_analyze, name='ai_analyze'),
    path('api/save-prescription/', views.save_prescription, name='save_prescription'),
    path('api/process-bill/', views.pharmacist_process_bill, name='process_bill'),
]
