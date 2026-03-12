from django.contrib import admin
from .models import (
    User, Hospital, Department, DoctorProfile, PatientProfile,
    ReceptionistProfile, PharmacistProfile, HealthOfficerProfile,
    Appointment, Medicine, Prescription, PrescriptionMedicine,
    PharmacyStock, PharmacyBill, BillItem, Pharmacy
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'email', 'phone')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'hospital_type', 'city', 'phone', 'is_active')
    list_filter = ('hospital_type', 'is_active', 'city')
    search_fields = ('name', 'code', 'city')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'hospital', 'is_active')
    list_filter = ('hospital', 'is_active')


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'hospital', 'specialization', 'license_number', 'is_active')
    list_filter = ('hospital', 'specialization', 'is_active')


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'aadhar_number', 'blood_group')
    search_fields = ('aadhar_number', 'user__first_name', 'user__last_name')


@admin.register(ReceptionistProfile)
class ReceptionistProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'hospital', 'employee_id', 'shift')


@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    list_display = ('name', 'hospital', 'license_number', 'is_active')


@admin.register(PharmacistProfile)
class PharmacistProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'pharmacy', 'license_number')


@admin.register(HealthOfficerProfile)
class HealthOfficerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'officer_id', 'region', 'designation')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_id', 'patient', 'doctor', 'date', 'time_slot', 'status', 'appointment_type')
    list_filter = ('status', 'appointment_type', 'date')
    search_fields = ('appointment_id', 'patient__aadhar_number')


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'generic_name', 'category', 'price', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'generic_name')


class PrescriptionMedicineInline(admin.TabularInline):
    model = PrescriptionMedicine
    extra = 1


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('prescription_id', 'patient', 'doctor', 'created_at', 'is_dispensed')
    list_filter = ('is_dispensed', 'created_at')
    inlines = [PrescriptionMedicineInline]


@admin.register(PharmacyStock)
class PharmacyStockAdmin(admin.ModelAdmin):
    list_display = ('medicine', 'pharmacy', 'quantity', 'selling_price', 'expiry_date')
    list_filter = ('pharmacy',)


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 1


@admin.register(PharmacyBill)
class PharmacyBillAdmin(admin.ModelAdmin):
    list_display = ('bill_id', 'patient', 'pharmacy', 'net_amount', 'payment_method', 'is_paid')
    list_filter = ('is_paid', 'payment_method')
    inlines = [BillItemInline]
