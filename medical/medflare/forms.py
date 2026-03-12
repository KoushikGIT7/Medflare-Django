from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    User, Hospital, Department, DoctorProfile, PatientProfile,
    ReceptionistProfile, PharmacistProfile, HealthOfficerProfile,
    Appointment, Medicine, Prescription, PrescriptionMedicine,
    PharmacyStock, PharmacyBill, Pharmacy
)
from django.utils import timezone


class UserRegistrationForm(UserCreationForm):
    """Registration form for all user roles."""
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone',
                  'date_of_birth', 'gender', 'address', 'city', 'state', 'pincode',
                  'password1', 'password2']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.role = kwargs.pop('role', 'patient')
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class PatientRegistrationForm(forms.ModelForm):
    """Additional patient fields during registration."""
    class Meta:
        model = PatientProfile
        fields = ['aadhar_number', 'blood_group', 'allergies', 'chronic_conditions',
                  'emergency_contact_name', 'emergency_contact_phone',
                  'height_cm', 'weight_kg']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class LoginForm(forms.Form):
    """Login form."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class AppointmentBookingForm(forms.ModelForm):
    """Form for booking an appointment."""
    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time_slot', 'symptoms']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'min': timezone.now().date().isoformat()}),
            'time_slot': forms.TimeInput(attrs={'type': 'time'}),
            'symptoms': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, hospital=None, **kwargs):
        super().__init__(*args, **kwargs)
        if hospital:
            self.fields['doctor'].queryset = DoctorProfile.objects.filter(
                hospital=hospital, is_active=True
            )
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class WalkInBookingForm(forms.Form):
    """Walk-in booking by receptionist."""
    aadhar_number = forms.CharField(
        max_length=12, min_length=12,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter 12-digit Aadhar Number'})
    )
    doctor = forms.ModelChoiceField(
        queryset=DoctorProfile.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    symptoms = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Symptoms (optional)'})
    )

    def __init__(self, *args, hospital=None, **kwargs):
        super().__init__(*args, **kwargs)
        if hospital:
            self.fields['doctor'].queryset = DoctorProfile.objects.filter(
                hospital=hospital, is_active=True
            )


class PrescriptionMedicineForm(forms.ModelForm):
    """Form for adding medicines to prescription."""
    class Meta:
        model = PrescriptionMedicine
        fields = ['medicine', 'dosage', 'timing', 'food_relation', 'duration_days',
                  'special_instructions', 'quantity']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class MedicineForm(forms.ModelForm):
    """Form for adding/editing medicines."""
    class Meta:
        model = Medicine
        fields = ['name', 'generic_name', 'category', 'manufacturer', 'composition',
                  'dosage_form', 'strength', 'price', 'requires_prescription',
                  'side_effects', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class StockUpdateForm(forms.ModelForm):
    """Form for updating pharmacy stock."""
    class Meta:
        model = PharmacyStock
        fields = ['medicine', 'quantity', 'batch_number', 'expiry_date',
                  'purchase_price', 'selling_price', 'reorder_level']
        widgets = {
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class HospitalForm(forms.ModelForm):
    """Form for managing hospitals."""
    class Meta:
        model = Hospital
        fields = ['name', 'code', 'hospital_type', 'address', 'city', 'state',
                  'pincode', 'phone', 'email', 'website', 'total_beds']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ProfileUpdateForm(forms.ModelForm):
    """Update user profile."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'address',
                  'city', 'state', 'pincode', 'avatar']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
