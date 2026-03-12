from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.utils import timezone
import uuid


class User(AbstractUser):
    """Extended User model with role-based access."""
    ROLE_CHOICES = (
        ('health_officer', 'Health Officer'),
        ('doctor', 'Doctor'),
        ('receptionist', 'Receptionist/Clerk'),
        ('patient', 'Patient'),
        ('pharmacist', 'Pharmacist'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender_choices = (('M', 'Male'), ('F', 'Female'), ('O', 'Other'))
    gender = models.CharField(max_length=1, choices=gender_choices, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"


class Hospital(models.Model):
    """Hospital registered in the MedFlare system."""
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True)
    hospital_type = models.CharField(max_length=50, choices=(
        ('government', 'Government'),
        ('private', 'Private'),
        ('charitable', 'Charitable Trust'),
    ), default='private')
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    established_date = models.DateField(blank=True, null=True)
    total_beds = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    logo = models.ImageField(upload_to='hospital_logos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def doctor_count(self):
        return self.doctorprofile_set.filter(is_active=True).count()

    @property
    def receptionist_count(self):
        return self.receptionistprofile_set.count()

    @property
    def patient_count(self):
        return Appointment.objects.filter(hospital=self).values('patient').distinct().count()


class Department(models.Model):
    """Department within a hospital."""
    name = models.CharField(max_length=100)
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='departments')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('name', 'hospital')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.hospital.name}"


class DoctorProfile(models.Model):
    """Doctor profile linked to User."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    specialization = models.CharField(max_length=200)
    qualification = models.CharField(max_length=300)
    license_number = models.CharField(max_length=50, unique=True)
    experience_years = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    bio = models.TextField(blank=True)
    available_from = models.TimeField(default='09:00')
    available_to = models.TimeField(default='17:00')
    max_patients_per_day = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"

    @property
    def today_appointments(self):
        today = timezone.now().date()
        return self.appointments.filter(date=today).count()

    @property
    def available_slots_today(self):
        return max(0, self.max_patients_per_day - self.today_appointments)


class PatientProfile(models.Model):
    """Patient profile with Aadhar-based unique ID."""
    aadhar_validator = RegexValidator(
        regex=r'^\d{12}$',
        message='Aadhar number must be exactly 12 digits.'
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    aadhar_number = models.CharField(max_length=12, unique=True, validators=[aadhar_validator])
    blood_group = models.CharField(max_length=5, choices=(
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'), ('AB+', 'AB+'), ('AB-', 'AB-'),
    ), blank=True)
    allergies = models.TextField(blank=True, help_text='Known allergies')
    chronic_conditions = models.TextField(blank=True, help_text='Chronic medical conditions')
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    insurance_provider = models.CharField(max_length=200, blank=True)
    insurance_id = models.CharField(max_length=100, blank=True)
    height_cm = models.FloatField(blank=True, null=True)
    weight_kg = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} (Aadhar: {self.aadhar_number})"

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            height_m = self.height_cm / 100
            return round(self.weight_kg / (height_m ** 2), 1)
        return None


class ReceptionistProfile(models.Model):
    """Receptionist/Clerk profile."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='receptionist_profile')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=50, unique=True)
    shift = models.CharField(max_length=20, choices=(
        ('morning', 'Morning (6AM-2PM)'),
        ('afternoon', 'Afternoon (2PM-10PM)'),
        ('night', 'Night (10PM-6AM)'),
    ), default='morning')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.hospital.name}"


class Pharmacy(models.Model):
    """Pharmacy linked to a hospital."""
    name = models.CharField(max_length=255)
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='pharmacies')
    license_number = models.CharField(max_length=100, unique=True)
    phone = models.CharField(max_length=15, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Pharmacies'

    def __str__(self):
        return f"{self.name} - {self.hospital.name}"


class PharmacistProfile(models.Model):
    """Pharmacist profile."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='pharmacist_profile')
    pharmacy = models.ForeignKey(Pharmacy, on_delete=models.CASCADE)
    license_number = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.pharmacy.name}"


class HealthOfficerProfile(models.Model):
    """Health Officer profile."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='officer_profile')
    officer_id = models.CharField(max_length=50, unique=True)
    region = models.CharField(max_length=200)
    designation = models.CharField(max_length=200, default='District Health Officer')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.region}"


class Appointment(models.Model):
    """Appointment between a patient and doctor."""
    STATUS_CHOICES = (
        ('booked', 'Booked'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    )
    TYPE_CHOICES = (
        ('online', 'Online Booking'),
        ('walkin', 'Walk-in'),
    )
    appointment_id = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='appointments')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    date = models.DateField()
    time_slot = models.TimeField()
    appointment_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='online')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='booked')
    symptoms = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    verified_by = models.ForeignKey(ReceptionistProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-time_slot']
        unique_together = ('doctor', 'date', 'time_slot')

    def save(self, *args, **kwargs):
        if not self.appointment_id:
            self.appointment_id = f"APT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.appointment_id} - {self.patient.user.get_full_name()} with Dr. {self.doctor.user.get_full_name()}"


class Medicine(models.Model):
    """Medicine catalog."""
    CATEGORY_CHOICES = (
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('ointment', 'Ointment'),
        ('drops', 'Drops'),
        ('inhaler', 'Inhaler'),
        ('powder', 'Powder'),
        ('other', 'Other'),
    )
    name = models.CharField(max_length=255)
    generic_name = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='tablet')
    manufacturer = models.CharField(max_length=255, blank=True)
    composition = models.TextField(blank=True)
    dosage_form = models.CharField(max_length=100, blank=True)
    strength = models.CharField(max_length=100, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    requires_prescription = models.BooleanField(default=True)
    side_effects = models.TextField(blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.strength})" if self.strength else self.name


class Prescription(models.Model):
    """Prescription generated by a doctor for a patient."""
    prescription_id = models.CharField(max_length=20, unique=True, editable=False)
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='prescription')
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='prescriptions')
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name='prescriptions')
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    diagnosis = models.TextField(help_text='AI-generated or manual diagnosis')
    ai_conversation_summary = models.TextField(blank=True, help_text='AI-generated conversation summary')
    problem_statements = models.JSONField(default=list, blank=True, help_text='AI-detected problem statements')
    symptoms_noted = models.TextField(blank=True)
    vital_signs = models.JSONField(default=dict, blank=True)
    advice = models.TextField(blank=True)
    follow_up_date = models.DateField(blank=True, null=True)
    follow_up_required = models.BooleanField(default=False)
    is_dispensed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.prescription_id:
            self.prescription_id = f"RX-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.prescription_id} - {self.patient.user.get_full_name()}"


class PrescriptionMedicine(models.Model):
    """Medicine prescribed in a prescription."""
    TIMING_CHOICES = (
        ('morning', 'Morning'),
        ('afternoon', 'Afternoon'),
        ('night', 'Night'),
        ('morning_afternoon', 'Morning & Afternoon'),
        ('morning_night', 'Morning & Night'),
        ('afternoon_night', 'Afternoon & Night'),
        ('morning_afternoon_night', 'Morning, Afternoon & Night'),
    )
    FOOD_CHOICES = (
        ('before', 'Before Food'),
        ('after', 'After Food'),
    )
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='medicines')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    dosage = models.CharField(max_length=100, help_text='e.g., 1 tablet, 5ml')
    timing = models.CharField(max_length=30, choices=TIMING_CHOICES)
    food_relation = models.CharField(max_length=10, choices=FOOD_CHOICES, default='after')
    duration_days = models.PositiveIntegerField(default=5)
    special_instructions = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.medicine.name} - {self.get_timing_display()}"


class PharmacyStock(models.Model):
    """Stock tracking for pharmacy."""
    pharmacy = models.ForeignKey(Pharmacy, on_delete=models.CASCADE, related_name='stocks')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    batch_number = models.CharField(max_length=50, blank=True)
    expiry_date = models.DateField(blank=True, null=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reorder_level = models.PositiveIntegerField(default=10)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('pharmacy', 'medicine', 'batch_number')

    def __str__(self):
        return f"{self.medicine.name} - {self.pharmacy.name} (Qty: {self.quantity})"

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level


class PharmacyBill(models.Model):
    """Billing for pharmacy transactions."""
    bill_id = models.CharField(max_length=20, unique=True, editable=False)
    pharmacy = models.ForeignKey(Pharmacy, on_delete=models.CASCADE, related_name='bills')
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='pharmacy_bills')
    prescription = models.ForeignKey(Prescription, on_delete=models.SET_NULL, null=True, blank=True)
    pharmacist = models.ForeignKey(PharmacistProfile, on_delete=models.SET_NULL, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=(
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('upi', 'UPI'),
        ('insurance', 'Insurance'),
    ), default='cash')
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.bill_id:
            self.bill_id = f"BILL-{uuid.uuid4().hex[:6].upper()}"
        self.net_amount = self.total_amount - self.discount
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.bill_id} - ₹{self.net_amount}"


class BillItem(models.Model):
    """Individual items in a pharmacy bill."""
    bill = models.ForeignKey(PharmacyBill, on_delete=models.CASCADE, related_name='items')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.medicine.name} x {self.quantity}"
