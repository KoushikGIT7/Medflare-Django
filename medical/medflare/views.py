from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.db.models import Count, Sum, Q, F
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import json

from .models import (
    User, Hospital, Department, DoctorProfile, PatientProfile,
    ReceptionistProfile, PharmacistProfile, HealthOfficerProfile,
    Appointment, Medicine, Prescription, PrescriptionMedicine,
    PharmacyStock, PharmacyBill, BillItem, Pharmacy
)
from .forms import (
    UserRegistrationForm, PatientRegistrationForm, LoginForm,
    AppointmentBookingForm, WalkInBookingForm, MedicineForm,
    StockUpdateForm, HospitalForm, ProfileUpdateForm
)
from .decorators import (
    role_required, doctor_required, patient_required,
    receptionist_required, pharmacist_required, officer_required
)
from .utils import analyze_conversation, search_medicines


# ============================================================
#  PUBLIC VIEWS
# ============================================================

def landing_page(request):
    """Landing page for the application."""
    if request.user.is_authenticated:
        return redirect('medflare:dashboard')
    hospitals = Hospital.objects.filter(is_active=True)[:6]
    stats = {
        'hospitals': Hospital.objects.filter(is_active=True).count(),
        'doctors': DoctorProfile.objects.filter(is_active=True).count(),
        'patients': PatientProfile.objects.count(),
        'appointments': Appointment.objects.filter(status='completed').count(),
    }
    return render(request, 'medflare/landing.html', {'hospitals': hospitals, 'stats': stats})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('medflare:dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                return redirect('medflare:dashboard')
            else:
                messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = LoginForm()
    return render(request, 'medflare/login.html', {'form': form})


def register_view(request):
    """Patient registration."""
    if request.user.is_authenticated:
        return redirect('medflare:dashboard')
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST, role='patient')
        patient_form = PatientRegistrationForm(request.POST)
        if user_form.is_valid() and patient_form.is_valid():
            user = user_form.save(commit=False)
            user.role = 'patient'
            user.save()
            patient = patient_form.save(commit=False)
            patient.user = user
            patient.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to MedFlare.')
            return redirect('medflare:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserRegistrationForm(role='patient')
        patient_form = PatientRegistrationForm()
    return render(request, 'medflare/register.html', {
        'user_form': user_form,
        'patient_form': patient_form
    })


def logout_view(request):
    """User logout."""
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('medflare:landing')


# ============================================================
#  DASHBOARD
# ============================================================

@login_required
def dashboard(request):
    """Role-based dashboard routing."""
    user = request.user
    if user.role == 'doctor':
        return doctor_dashboard(request)
    elif user.role == 'patient':
        return patient_dashboard(request)
    elif user.role == 'receptionist':
        return receptionist_dashboard(request)
    elif user.role == 'pharmacist':
        return pharmacist_dashboard(request)
    elif user.role == 'health_officer':
        return officer_dashboard(request)
    else:
        return render(request, 'medflare/dashboard_base.html')


# ============================================================
#  DOCTOR VIEWS
# ============================================================

def doctor_dashboard(request):
    """Doctor dashboard with stats and today's appointments."""
    profile = request.user.doctor_profile
    today = timezone.now().date()
    today_appointments = Appointment.objects.filter(
        doctor=profile, date=today
    ).select_related('patient__user').order_by('time_slot')
    pending = today_appointments.filter(status__in=['booked', 'confirmed']).count()
    completed = today_appointments.filter(status='completed').count()
    total_patients = Appointment.objects.filter(doctor=profile).values('patient').distinct().count()

    recent_prescriptions = Prescription.objects.filter(doctor=profile).select_related(
        'patient__user'
    ).order_by('-created_at')[:5]

    context = {
        'profile': profile,
        'today_appointments': today_appointments,
        'pending_count': pending,
        'completed_count': completed,
        'total_patients': total_patients,
        'available_slots': profile.available_slots_today,
        'recent_prescriptions': recent_prescriptions,
    }
    return render(request, 'medflare/doctor/dashboard.html', context)


@login_required
@doctor_required
def doctor_consult(request, appointment_id):
    """Doctor consultation view with AI integration."""
    appointment = get_object_or_404(
        Appointment, appointment_id=appointment_id, doctor=request.user.doctor_profile
    )
    patient = appointment.patient
    patient_history = Prescription.objects.filter(patient=patient).order_by('-created_at')[:10]
    medicines = Medicine.objects.filter(is_active=True).order_by('name')
    past_appointments = Appointment.objects.filter(
        patient=patient, status='completed'
    ).exclude(id=appointment.id).order_by('-date')[:5]

    # Update appointment status
    if appointment.status in ['booked', 'confirmed']:
        appointment.status = 'in_progress'
        appointment.save()

    context = {
        'appointment': appointment,
        'patient': patient,
        'patient_history': patient_history,
        'medicines': medicines,
        'past_appointments': past_appointments,
    }
    return render(request, 'medflare/doctor/consult.html', context)


@login_required
@doctor_required
def doctor_lookup_patient(request):
    """Lookup patient by Aadhar number."""
    patient = None
    appointments = []
    if request.method == 'POST' or request.GET.get('aadhar'):
        aadhar = request.POST.get('aadhar_number') or request.GET.get('aadhar')
        try:
            patient = PatientProfile.objects.get(aadhar_number=aadhar)
            appointments = Appointment.objects.filter(
                patient=patient, doctor=request.user.doctor_profile,
                date=timezone.now().date()
            )
        except PatientProfile.DoesNotExist:
            messages.error(request, f'No patient found with Aadhar: {aadhar}')
    return render(request, 'medflare/doctor/lookup.html', {
        'patient': patient, 'appointments': appointments
    })


@login_required
@doctor_required
@csrf_exempt
def ai_analyze(request):
    """API endpoint for AI analysis of conversation."""
    if request.method == 'POST':
        data = json.loads(request.body)
        transcript = data.get('transcript', '')
        language = data.get('language', 'en')
        result = analyze_conversation(transcript, language)
        return JsonResponse(result)
    return JsonResponse({'error': 'POST required'}, status=400)


@login_required
@doctor_required
@csrf_exempt
def save_prescription(request):
    """Save prescription after consultation."""
    if request.method == 'POST':
        data = json.loads(request.body)
        appointment_id = data.get('appointment_id')
        appointment = get_object_or_404(
            Appointment, appointment_id=appointment_id
        )

        # Create prescription
        prescription = Prescription.objects.create(
            appointment=appointment,
            patient=appointment.patient,
            doctor=appointment.doctor,
            hospital=appointment.hospital,
            diagnosis=data.get('diagnosis', ''),
            ai_conversation_summary=data.get('ai_summary', ''),
            problem_statements=data.get('problem_statements', []),
            symptoms_noted=data.get('symptoms', ''),
            vital_signs=data.get('vital_signs', {}),
            advice=data.get('advice', ''),
            follow_up_required=data.get('follow_up_required', False),
            follow_up_date=data.get('follow_up_date') or None,
        )

        # Add medicines
        for med_data in data.get('medicines', []):
            try:
                medicine = Medicine.objects.get(id=med_data['medicine_id'])
                PrescriptionMedicine.objects.create(
                    prescription=prescription,
                    medicine=medicine,
                    dosage=med_data.get('dosage', ''),
                    timing=med_data.get('timing', 'morning'),
                    food_relation=med_data.get('food_relation', 'after'),
                    duration_days=med_data.get('duration_days', 5),
                    special_instructions=med_data.get('instructions', ''),
                    quantity=med_data.get('quantity', 1),
                )
            except Medicine.DoesNotExist:
                continue

        # Mark appointment as completed
        appointment.status = 'completed'
        appointment.save()

        return JsonResponse({
            'success': True,
            'prescription_id': prescription.prescription_id,
            'message': 'Prescription saved successfully!'
        })
    return JsonResponse({'error': 'POST required'}, status=400)


@login_required
@doctor_required
def doctor_appointments(request):
    """View all appointments for a doctor."""
    profile = request.user.doctor_profile
    date_filter = request.GET.get('date', '')
    status_filter = request.GET.get('status', '')

    appointments = Appointment.objects.filter(doctor=profile).select_related('patient__user')
    if date_filter:
        appointments = appointments.filter(date=date_filter)
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    paginator = Paginator(appointments, 15)
    page = request.GET.get('page')
    appointments = paginator.get_page(page)

    return render(request, 'medflare/doctor/appointments.html', {
        'appointments': appointments,
        'date_filter': date_filter,
        'status_filter': status_filter,
    })


@login_required
@doctor_required
def doctor_patients(request):
    """View all patients assigned to doctor."""
    profile = request.user.doctor_profile
    patient_ids = Appointment.objects.filter(doctor=profile).values_list('patient_id', flat=True).distinct()
    patients = PatientProfile.objects.filter(id__in=patient_ids).select_related('user')
    search = request.GET.get('search', '')
    if search:
        patients = patients.filter(
            Q(aadhar_number__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search)
        )
    paginator = Paginator(patients, 15)
    page = request.GET.get('page')
    patients = paginator.get_page(page)
    return render(request, 'medflare/doctor/patients.html', {'patients': patients, 'search': search})


# ============================================================
#  PATIENT VIEWS
# ============================================================

def patient_dashboard(request):
    """Patient dashboard with appointments and health records."""
    profile = request.user.patient_profile
    upcoming = Appointment.objects.filter(
        patient=profile, date__gte=timezone.now().date(),
        status__in=['booked', 'confirmed']
    ).select_related('doctor__user', 'hospital').order_by('date', 'time_slot')[:5]

    recent_prescriptions = Prescription.objects.filter(
        patient=profile
    ).select_related('doctor__user', 'hospital').order_by('-created_at')[:5]

    past_appointments = Appointment.objects.filter(
        patient=profile, status='completed'
    ).count()

    context = {
        'profile': profile,
        'upcoming_appointments': upcoming,
        'recent_prescriptions': recent_prescriptions,
        'past_appointments_count': past_appointments,
        'total_prescriptions': Prescription.objects.filter(patient=profile).count(),
    }
    return render(request, 'medflare/patient/dashboard.html', context)


@login_required
@patient_required
def patient_book_appointment(request):
    """Patient books an appointment online."""
    hospitals = Hospital.objects.filter(is_active=True)
    selected_hospital = request.GET.get('hospital')
    doctors = []

    if selected_hospital:
        doctors = DoctorProfile.objects.filter(
            hospital_id=selected_hospital, is_active=True
        ).select_related('user', 'department')

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        date = request.POST.get('date')
        time_slot = request.POST.get('time_slot')
        symptoms = request.POST.get('symptoms', '')

        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
            # Check if slot is available
            existing = Appointment.objects.filter(
                doctor=doctor, date=date, time_slot=time_slot
            ).exclude(status='cancelled').exists()

            if existing:
                messages.error(request, 'This time slot is already booked. Please choose another.')
            else:
                Appointment.objects.create(
                    patient=request.user.patient_profile,
                    doctor=doctor,
                    hospital=doctor.hospital,
                    date=date,
                    time_slot=time_slot,
                    symptoms=symptoms,
                    appointment_type='online',
                    status='booked',
                )
                messages.success(request, 'Appointment booked successfully! Please arrive 15 minutes early.')
                return redirect('medflare:patient_appointments')
        except Exception as e:
            messages.error(request, f'Error booking appointment: {str(e)}')

    return render(request, 'medflare/patient/book_appointment.html', {
        'hospitals': hospitals,
        'doctors': doctors,
        'selected_hospital': selected_hospital,
    })


@login_required
@patient_required
def patient_appointments(request):
    """View patient's appointments."""
    profile = request.user.patient_profile
    appointments = Appointment.objects.filter(
        patient=profile
    ).select_related('doctor__user', 'hospital').order_by('-date', '-time_slot')

    paginator = Paginator(appointments, 10)
    page = request.GET.get('page')
    appointments = paginator.get_page(page)

    return render(request, 'medflare/patient/appointments.html', {'appointments': appointments})


@login_required
@patient_required
def patient_health_records(request):
    """View patient's health records and prescriptions."""
    profile = request.user.patient_profile
    prescriptions = Prescription.objects.filter(
        patient=profile
    ).select_related('doctor__user', 'hospital').prefetch_related('medicines__medicine').order_by('-created_at')

    paginator = Paginator(prescriptions, 10)
    page = request.GET.get('page')
    prescriptions = paginator.get_page(page)

    return render(request, 'medflare/patient/health_records.html', {
        'prescriptions': prescriptions,
        'profile': profile,
    })


@login_required
@patient_required
def patient_profile(request):
    """View/edit patient profile."""
    profile = request.user.patient_profile
    if request.method == 'POST':
        user_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if user_form.is_valid():
            user_form.save()
            # Update patient-specific fields
            profile.blood_group = request.POST.get('blood_group', profile.blood_group)
            profile.allergies = request.POST.get('allergies', profile.allergies)
            profile.emergency_contact_name = request.POST.get('emergency_contact_name', profile.emergency_contact_name)
            profile.emergency_contact_phone = request.POST.get('emergency_contact_phone', profile.emergency_contact_phone)
            profile.height_cm = request.POST.get('height_cm') or profile.height_cm
            profile.weight_kg = request.POST.get('weight_kg') or profile.weight_kg
            profile.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('medflare:patient_profile')
    else:
        user_form = ProfileUpdateForm(instance=request.user)

    return render(request, 'medflare/patient/profile.html', {
        'user_form': user_form,
        'profile': profile,
    })


@login_required
@patient_required
def patient_cancel_appointment(request, appointment_id):
    """Cancel an appointment."""
    appointment = get_object_or_404(
        Appointment, appointment_id=appointment_id,
        patient=request.user.patient_profile
    )
    if appointment.status in ['booked', 'confirmed']:
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'Appointment cancelled successfully.')
    else:
        messages.error(request, 'This appointment cannot be cancelled.')
    return redirect('medflare:patient_appointments')


# ============================================================
#  RECEPTIONIST VIEWS
# ============================================================

def receptionist_dashboard(request):
    """Receptionist dashboard."""
    profile = request.user.receptionist_profile
    today = timezone.now().date()

    today_appointments = Appointment.objects.filter(
        hospital=profile.hospital, date=today
    ).select_related('patient__user', 'doctor__user').order_by('time_slot')

    pending_online = today_appointments.filter(
        appointment_type='online', status='booked'
    ).count()
    confirmed_count = today_appointments.filter(status='confirmed').count()
    walkin_count = today_appointments.filter(appointment_type='walkin').count()

    context = {
        'profile': profile,
        'today_appointments': today_appointments,
        'pending_online': pending_online,
        'confirmed_count': confirmed_count,
        'walkin_count': walkin_count,
        'total_today': today_appointments.count(),
    }
    return render(request, 'medflare/receptionist/dashboard.html', context)


@login_required
@receptionist_required
def receptionist_walkin(request):
    """Walk-in appointment booking."""
    profile = request.user.receptionist_profile

    if request.method == 'POST':
        aadhar = request.POST.get('aadhar_number')
        doctor_id = request.POST.get('doctor')
        symptoms = request.POST.get('symptoms', '')

        try:
            patient = PatientProfile.objects.get(aadhar_number=aadhar)
        except PatientProfile.DoesNotExist:
            messages.error(request, f'No patient found with Aadhar: {aadhar}. Please register the patient first.')
            return redirect('medflare:receptionist_walkin')

        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
            now = timezone.now()
            appointment = Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                hospital=profile.hospital,
                date=now.date(),
                time_slot=now.time().replace(second=0, microsecond=0),
                symptoms=symptoms,
                appointment_type='walkin',
                status='confirmed',
                verified_by=profile,
            )
            messages.success(request, f'Walk-in appointment created: {appointment.appointment_id}')
            return redirect('medflare:receptionist_dashboard')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')

    doctors = DoctorProfile.objects.filter(
        hospital=profile.hospital, is_active=True
    ).select_related('user')

    return render(request, 'medflare/receptionist/walkin.html', {'doctors': doctors})


@login_required
@receptionist_required
def receptionist_verify(request):
    """Verify online appointments."""
    profile = request.user.receptionist_profile
    today = timezone.now().date()
    pending = Appointment.objects.filter(
        hospital=profile.hospital, date=today,
        appointment_type='online', status='booked'
    ).select_related('patient__user', 'doctor__user').order_by('time_slot')

    return render(request, 'medflare/receptionist/verify.html', {'pending': pending})


@login_required
@receptionist_required
def receptionist_confirm_appointment(request, appointment_id):
    """Confirm an online appointment."""
    appointment = get_object_or_404(Appointment, appointment_id=appointment_id)
    profile = request.user.receptionist_profile
    appointment.status = 'confirmed'
    appointment.verified_by = profile
    appointment.save()
    messages.success(request, f'Appointment {appointment_id} confirmed.')
    return redirect('medflare:receptionist_verify')


@login_required
@receptionist_required
def receptionist_queue(request):
    """Patient queue management."""
    profile = request.user.receptionist_profile
    today = timezone.now().date()
    queue = Appointment.objects.filter(
        hospital=profile.hospital, date=today,
        status__in=['confirmed', 'in_progress']
    ).select_related('patient__user', 'doctor__user').order_by('time_slot')

    return render(request, 'medflare/receptionist/queue.html', {'queue': queue})


# ============================================================
#  PHARMACIST VIEWS
# ============================================================

def pharmacist_dashboard(request):
    """Pharmacist dashboard."""
    profile = request.user.pharmacist_profile
    pharmacy = profile.pharmacy

    low_stock = PharmacyStock.objects.filter(
        pharmacy=pharmacy, quantity__lte=F('reorder_level')
    ).select_related('medicine')[:10]

    today = timezone.now().date()
    today_bills = PharmacyBill.objects.filter(
        pharmacy=pharmacy, created_at__date=today
    )
    today_revenue = today_bills.aggregate(total=Sum('net_amount'))['total'] or 0
    today_bill_count = today_bills.count()

    # Most sold drugs (last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    most_sold = BillItem.objects.filter(
        bill__pharmacy=pharmacy, bill__created_at__date__gte=thirty_days_ago
    ).values('medicine__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('-total_qty')[:10]

    total_stock_items = PharmacyStock.objects.filter(pharmacy=pharmacy).count()

    context = {
        'profile': profile,
        'pharmacy': pharmacy,
        'low_stock': low_stock,
        'today_revenue': today_revenue,
        'today_bill_count': today_bill_count,
        'most_sold': most_sold,
        'total_stock_items': total_stock_items,
        'low_stock_count': low_stock.count(),
    }
    return render(request, 'medflare/pharmacist/dashboard.html', context)


@login_required
@pharmacist_required
def pharmacist_dispense(request):
    """Dispense medicine by looking up patient Aadhar."""
    profile = request.user.pharmacist_profile
    patient = None
    prescriptions = []

    if request.method == 'POST' or request.GET.get('aadhar'):
        aadhar = request.POST.get('aadhar_number') or request.GET.get('aadhar')
        try:
            patient = PatientProfile.objects.get(aadhar_number=aadhar)
            prescriptions = Prescription.objects.filter(
                patient=patient, is_dispensed=False
            ).select_related('doctor__user', 'hospital').prefetch_related('medicines__medicine').order_by('-created_at')
        except PatientProfile.DoesNotExist:
            messages.error(request, f'No patient found with Aadhar: {aadhar}')

    return render(request, 'medflare/pharmacist/dispense.html', {
        'patient': patient,
        'prescriptions': prescriptions,
    })


@login_required
@pharmacist_required
@csrf_exempt
def pharmacist_process_bill(request):
    """Process pharmacy bill for a prescription."""
    if request.method == 'POST':
        data = json.loads(request.body)
        profile = request.user.pharmacist_profile
        prescription_id = data.get('prescription_id')
        payment_method = data.get('payment_method', 'cash')
        discount = float(data.get('discount', 0))

        try:
            prescription = Prescription.objects.get(prescription_id=prescription_id)
            patient = prescription.patient
            pharmacy = profile.pharmacy

            # Create bill
            bill = PharmacyBill.objects.create(
                pharmacy=pharmacy,
                patient=patient,
                prescription=prescription,
                pharmacist=profile,
                payment_method=payment_method,
                discount=discount,
                is_paid=True,
            )

            total = 0
            for med in data.get('items', []):
                medicine = Medicine.objects.get(id=med['medicine_id'])
                qty = int(med['quantity'])
                # Get stock price
                stock = PharmacyStock.objects.filter(
                    pharmacy=pharmacy, medicine=medicine, quantity__gt=0
                ).first()
                unit_price = float(stock.selling_price) if stock else float(medicine.price)

                BillItem.objects.create(
                    bill=bill,
                    medicine=medicine,
                    quantity=qty,
                    unit_price=unit_price,
                    total_price=unit_price * qty,
                )
                total += unit_price * qty

                # Update stock
                if stock:
                    stock.quantity = max(0, stock.quantity - qty)
                    stock.save()

            bill.total_amount = total
            bill.net_amount = total - discount
            bill.save()

            prescription.is_dispensed = True
            prescription.save()

            return JsonResponse({
                'success': True, 'bill_id': bill.bill_id,
                'total': float(bill.net_amount),
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'error': 'POST required'}, status=400)


@login_required
@pharmacist_required
def pharmacist_stock(request):
    """Manage pharmacy stock."""
    profile = request.user.pharmacist_profile
    pharmacy = profile.pharmacy

    stocks = PharmacyStock.objects.filter(pharmacy=pharmacy).select_related('medicine').order_by('medicine__name')
    search = request.GET.get('search', '')
    if search:
        stocks = stocks.filter(
            Q(medicine__name__icontains=search) | Q(medicine__generic_name__icontains=search)
        )

    if request.method == 'POST':
        form = StockUpdateForm(request.POST)
        if form.is_valid():
            stock = form.save(commit=False)
            stock.pharmacy = pharmacy
            stock.save()
            messages.success(request, 'Stock updated successfully!')
            return redirect('medflare:pharmacist_stock')
    else:
        form = StockUpdateForm()

    paginator = Paginator(stocks, 20)
    page = request.GET.get('page')
    stocks = paginator.get_page(page)

    return render(request, 'medflare/pharmacist/stock.html', {
        'stocks': stocks, 'form': form, 'search': search,
    })


@login_required
@pharmacist_required
def pharmacist_bills(request):
    """View pharmacy billing history."""
    profile = request.user.pharmacist_profile
    bills = PharmacyBill.objects.filter(
        pharmacy=profile.pharmacy
    ).select_related('patient__user').prefetch_related('items__medicine').order_by('-created_at')

    paginator = Paginator(bills, 15)
    page = request.GET.get('page')
    bills = paginator.get_page(page)

    return render(request, 'medflare/pharmacist/bills.html', {'bills': bills})


# ============================================================
#  HEALTH OFFICER VIEWS
# ============================================================

def officer_dashboard(request):
    """Health Officer analytics dashboard."""
    hospitals = Hospital.objects.filter(is_active=True)
    total_doctors = DoctorProfile.objects.filter(is_active=True).count()
    total_patients = PatientProfile.objects.count()
    total_appointments = Appointment.objects.count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    total_pharmacies = Pharmacy.objects.filter(is_active=True).count()
    total_receptionists = ReceptionistProfile.objects.count()

    # Monthly appointment trends (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_data = Appointment.objects.filter(
        created_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(count=Count('id')).order_by('month')

    context = {
        'hospitals': hospitals,
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'total_pharmacies': total_pharmacies,
        'total_receptionists': total_receptionists,
        'monthly_data': list(monthly_data),
    }
    return render(request, 'medflare/officer/dashboard.html', context)


@login_required
@officer_required
def officer_hospital_detail(request, hospital_id):
    """View hospital details with drill-down."""
    hospital = get_object_or_404(Hospital, id=hospital_id)
    doctors = DoctorProfile.objects.filter(hospital=hospital).select_related('user', 'department')
    receptionists = ReceptionistProfile.objects.filter(hospital=hospital).select_related('user')
    departments = Department.objects.filter(hospital=hospital)
    pharmacies = Pharmacy.objects.filter(hospital=hospital)

    # Patient count for this hospital
    patient_ids = Appointment.objects.filter(hospital=hospital).values_list('patient_id', flat=True).distinct()
    patient_count = patient_ids.count()

    # Recent appointments
    recent_appointments = Appointment.objects.filter(
        hospital=hospital
    ).select_related('patient__user', 'doctor__user').order_by('-date')[:20]

    context = {
        'hospital': hospital,
        'doctors': doctors,
        'receptionists': receptionists,
        'departments': departments,
        'pharmacies': pharmacies,
        'patient_count': patient_count,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'medflare/officer/hospital_detail.html', context)


@login_required
@officer_required
def officer_pharmacy_detail(request, pharmacy_id):
    """View pharmacy details."""
    pharmacy = get_object_or_404(Pharmacy, id=pharmacy_id)
    stocks = PharmacyStock.objects.filter(pharmacy=pharmacy).select_related('medicine')
    pharmacists = PharmacistProfile.objects.filter(pharmacy=pharmacy).select_related('user')

    # Drugs sold
    bills = PharmacyBill.objects.filter(pharmacy=pharmacy)
    drugs_sold = BillItem.objects.filter(
        bill__pharmacy=pharmacy
    ).values('medicine__name').annotate(
        total_qty=Sum('quantity'), total_revenue=Sum('total_price')
    ).order_by('-total_qty')[:20]

    patient_ids = bills.values_list('patient_id', flat=True).distinct()
    patient_list = PatientProfile.objects.filter(id__in=patient_ids).select_related('user')

    total_revenue = bills.aggregate(total=Sum('net_amount'))['total'] or 0

    context = {
        'pharmacy': pharmacy,
        'stocks': stocks,
        'pharmacists': pharmacists,
        'drugs_sold': drugs_sold,
        'patient_list': patient_list,
        'total_revenue': total_revenue,
        'total_bills': bills.count(),
    }
    return render(request, 'medflare/officer/pharmacy_detail.html', context)


@login_required
@officer_required
def officer_doctors(request):
    """View all doctors."""
    doctors = DoctorProfile.objects.filter(is_active=True).select_related('user', 'hospital', 'department')
    search = request.GET.get('search', '')
    if search:
        doctors = doctors.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(specialization__icontains=search)
        )
    paginator = Paginator(doctors, 20)
    page = request.GET.get('page')
    doctors = paginator.get_page(page)
    return render(request, 'medflare/officer/doctors.html', {'doctors': doctors, 'search': search})


@login_required
@officer_required
def officer_patients(request):
    """View all patients."""
    patients = PatientProfile.objects.all().select_related('user')
    search = request.GET.get('search', '')
    if search:
        patients = patients.filter(
            Q(aadhar_number__icontains=search) |
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search)
        )
    paginator = Paginator(patients, 20)
    page = request.GET.get('page')
    patients = paginator.get_page(page)
    return render(request, 'medflare/officer/patients.html', {'patients': patients, 'search': search})


# ============================================================
#  PRESCRIPTION VIEW & DOWNLOAD
# ============================================================

@login_required
def view_prescription(request, prescription_id):
    """View prescription details."""
    prescription = get_object_or_404(Prescription, prescription_id=prescription_id)
    # Access control
    user = request.user
    if user.role == 'patient' and prescription.patient.user != user:
        messages.error(request, 'Access denied.')
        return redirect('medflare:dashboard')
    if user.role == 'doctor' and prescription.doctor.user != user:
        messages.error(request, 'Access denied.')
        return redirect('medflare:dashboard')

    medicines = prescription.medicines.all().select_related('medicine')
    return render(request, 'medflare/prescription_view.html', {
        'prescription': prescription,
        'medicines': medicines,
    })


@login_required
def prescription_print(request, prescription_id):
    """Printable prescription page."""
    prescription = get_object_or_404(Prescription, prescription_id=prescription_id)
    medicines = prescription.medicines.all().select_related('medicine')
    return render(request, 'medflare/prescription_print.html', {
        'prescription': prescription,
        'medicines': medicines,
    })


# ============================================================
#  API ENDPOINTS
# ============================================================

@login_required
def api_get_doctors(request):
    """API to get doctors by hospital."""
    hospital_id = request.GET.get('hospital_id')
    if hospital_id:
        doctors = DoctorProfile.objects.filter(
            hospital_id=hospital_id, is_active=True
        ).select_related('user', 'department')
        data = [{
            'id': d.id,
            'name': f"Dr. {d.user.get_full_name()}",
            'specialization': d.specialization,
            'department': d.department.name if d.department else 'General',
            'fee': float(d.consultation_fee),
            'available_slots': d.available_slots_today,
        } for d in doctors]
        return JsonResponse({'doctors': data})
    return JsonResponse({'doctors': []})


@login_required
def api_get_slots(request):
    """API to get available time slots for a doctor on a date."""
    doctor_id = request.GET.get('doctor_id')
    date = request.GET.get('date')

    if doctor_id and date:
        try:
            doctor = DoctorProfile.objects.get(id=doctor_id)
            booked = Appointment.objects.filter(
                doctor=doctor, date=date
            ).exclude(status='cancelled').values_list('time_slot', flat=True)

            booked_times = [t.strftime('%H:%M') for t in booked]

            # Generate slots from available_from to available_to (30 min intervals)
            slots = []
            current = datetime.combine(datetime.today(), doctor.available_from)
            end = datetime.combine(datetime.today(), doctor.available_to)

            while current < end:
                time_str = current.strftime('%H:%M')
                slots.append({
                    'time': time_str,
                    'display': current.strftime('%I:%M %p'),
                    'available': time_str not in booked_times,
                })
                current += timedelta(minutes=30)

            return JsonResponse({'slots': slots, 'doctor_name': f"Dr. {doctor.user.get_full_name()}"})
        except DoctorProfile.DoesNotExist:
            pass

    return JsonResponse({'slots': []})


@login_required
def api_search_medicines(request):
    """API to search medicines."""
    query = request.GET.get('q', '')
    if query and len(query) >= 2:
        medicines = Medicine.objects.filter(
            Q(name__icontains=query) | Q(generic_name__icontains=query),
            is_active=True
        )[:20]
        data = [{
            'id': m.id,
            'name': m.name,
            'generic_name': m.generic_name,
            'category': m.get_category_display(),
            'strength': m.strength,
            'price': float(m.price),
        } for m in medicines]
        return JsonResponse({'medicines': data})
    return JsonResponse({'medicines': []})


@login_required
def api_patient_lookup(request):
    """API to lookup patient by Aadhar."""
    aadhar = request.GET.get('aadhar', '')
    if len(aadhar) == 12:
        try:
            patient = PatientProfile.objects.select_related('user').get(aadhar_number=aadhar)
            data = {
                'found': True,
                'name': patient.user.get_full_name(),
                'aadhar': patient.aadhar_number,
                'blood_group': patient.blood_group,
                'age': None,
                'gender': patient.user.get_gender_display() if patient.user.gender else '',
                'phone': patient.user.phone or '',
                'allergies': patient.allergies,
                'chronic_conditions': patient.chronic_conditions,
                'bmi': patient.bmi,
            }
            if patient.user.date_of_birth:
                today = timezone.now().date()
                data['age'] = today.year - patient.user.date_of_birth.year
            return JsonResponse(data)
        except PatientProfile.DoesNotExist:
            return JsonResponse({'found': False})
    return JsonResponse({'found': False})
