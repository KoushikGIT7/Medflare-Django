from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta, time
from medflare.models import (
    User, Hospital, Department, DoctorProfile, PatientProfile,
    ReceptionistProfile, PharmacistProfile, HealthOfficerProfile,
    Appointment, Medicine, Pharmacy, PharmacyStock
)


class Command(BaseCommand):
    help = 'Seed the database with sample data for MedFlare'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Seeding MedFlare database...\n')

        # ============ HOSPITALS ============
        h1 = Hospital.objects.get_or_create(
            code='AIIMS-DEL',
            defaults=dict(name='AIIMS New Delhi', hospital_type='government', address='Ansari Nagar, New Delhi',
                          city='New Delhi', state='Delhi', pincode='110029', phone='011-26588500',
                          email='info@aiims.edu', total_beds=2500)
        )[0]
        h2 = Hospital.objects.get_or_create(
            code='APOLLO-CHN',
            defaults=dict(name='Apollo Hospitals Chennai', hospital_type='private', address='21 Greams Lane, Chennai',
                          city='Chennai', state='Tamil Nadu', pincode='600006', phone='044-28290200',
                          email='info@apollohospitals.com', total_beds=700)
        )[0]
        h3 = Hospital.objects.get_or_create(
            code='FORTIS-BLR',
            defaults=dict(name='Fortis Hospital Bangalore', hospital_type='private', address='154/9 Bannerghatta Road',
                          city='Bangalore', state='Karnataka', pincode='560076', phone='080-66214444',
                          email='info@fortishealthcare.com', total_beds=500)
        )[0]
        self.stdout.write(f'  ✅ 3 Hospitals created')

        # ============ DEPARTMENTS ============
        dept_names = ['General Medicine', 'Cardiology', 'Orthopedics', 'Pediatrics', 'Dermatology', 'ENT', 'Neurology']
        for h in [h1, h2, h3]:
            for dn in dept_names:
                Department.objects.get_or_create(name=dn, hospital=h)
        self.stdout.write(f'  ✅ Departments created')

        # ============ DOCTORS ============
        doctors_data = [
            ('dr_sharma', 'Rajesh', 'Sharma', h1, 'Cardiology', 'MBBS, MD Cardiology', 'MCI-2001-001', 15, 800),
            ('dr_iyer', 'Priya', 'Iyer', h2, 'Pediatrics', 'MBBS, MD Pediatrics', 'MCI-2005-042', 10, 600),
            ('dr_kumar', 'Anil', 'Kumar', h1, 'General Medicine', 'MBBS, MD', 'MCI-2003-015', 12, 500),
            ('dr_patel', 'Neha', 'Patel', h3, 'Dermatology', 'MBBS, MD Dermatology', 'MCI-2008-088', 8, 700),
            ('dr_reddy', 'Suresh', 'Reddy', h2, 'Orthopedics', 'MBBS, MS Ortho', 'MCI-2002-030', 14, 900),
        ]
        for uname, fn, ln, hosp, spec, qual, lic, exp, fee in doctors_data:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults=dict(first_name=fn, last_name=ln, email=f'{uname}@medflare.in', role='doctor',
                              phone='9876543210', gender='M')
            )
            if created:
                user.set_password('doctor123')
                user.save()
            dept = Department.objects.filter(hospital=hosp, name__icontains=spec.split()[0]).first()
            DoctorProfile.objects.get_or_create(
                user=user,
                defaults=dict(hospital=hosp, department=dept, specialization=spec, qualification=qual,
                              license_number=lic, experience_years=exp, consultation_fee=fee,
                              available_from=time(9, 0), available_to=time(17, 0), max_patients_per_day=30)
            )
        self.stdout.write(f'  ✅ 5 Doctors created (password: doctor123)')

        # ============ PATIENTS ============
        patients_data = [
            ('patient_rahul', 'Rahul', 'Verma', '123456789012', 'O+', 'M'),
            ('patient_anita', 'Anita', 'Singh', '234567890123', 'B+', 'F'),
            ('patient_vikram', 'Vikram', 'Joshi', '345678901234', 'A+', 'M'),
            ('patient_meera', 'Meera', 'Nair', '456789012345', 'AB+', 'F'),
            ('patient_arjun', 'Arjun', 'Das', '567890123456', 'A-', 'M'),
        ]
        for uname, fn, ln, aadhar, bg, gen in patients_data:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults=dict(first_name=fn, last_name=ln, email=f'{uname}@gmail.com', role='patient',
                              phone='9988776655', gender=gen, city='New Delhi', state='Delhi')
            )
            if created:
                user.set_password('patient123')
                user.save()
            PatientProfile.objects.get_or_create(
                user=user,
                defaults=dict(aadhar_number=aadhar, blood_group=bg, height_cm=170, weight_kg=70,
                              emergency_contact_name='Family Member', emergency_contact_phone='9876543211')
            )
        self.stdout.write(f'  ✅ 5 Patients created (password: patient123)')

        # ============ RECEPTIONISTS ============
        for i, (hosp, code) in enumerate([(h1, 'REC-001'), (h2, 'REC-002'), (h3, 'REC-003')]):
            user, created = User.objects.get_or_create(
                username=f'receptionist_{i+1}',
                defaults=dict(first_name=f'Receptionist{i+1}', last_name='Staff', email=f'rec{i+1}@medflare.in',
                              role='receptionist', phone='9876500001')
            )
            if created:
                user.set_password('reception123')
                user.save()
            ReceptionistProfile.objects.get_or_create(user=user, defaults=dict(hospital=hosp, employee_id=code, shift='morning'))
        self.stdout.write(f'  ✅ 3 Receptionists created (password: reception123)')

        # ============ PHARMACIES & PHARMACISTS ============
        for i, hosp in enumerate([h1, h2, h3]):
            pharmacy, _ = Pharmacy.objects.get_or_create(
                license_number=f'PHARM-{hosp.code}',
                defaults=dict(name=f'{hosp.name} Pharmacy', hospital=hosp, phone=hosp.phone)
            )
            user, created = User.objects.get_or_create(
                username=f'pharmacist_{i+1}',
                defaults=dict(first_name=f'Pharmacist{i+1}', last_name='Staff', email=f'pharm{i+1}@medflare.in',
                              role='pharmacist', phone='9876500010')
            )
            if created:
                user.set_password('pharma123')
                user.save()
            PharmacistProfile.objects.get_or_create(
                user=user, defaults=dict(pharmacy=pharmacy, license_number=f'RPH-{i+1:04d}')
            )
        self.stdout.write(f'  ✅ 3 Pharmacies & Pharmacists created (password: pharma123)')

        # ============ HEALTH OFFICER ============
        user, created = User.objects.get_or_create(
            username='officer_1',
            defaults=dict(first_name='Deepak', last_name='Gupta', email='officer@medflare.in',
                          role='health_officer', phone='9876500020')
        )
        if created:
            user.set_password('officer123')
            user.save()
        HealthOfficerProfile.objects.get_or_create(
            user=user, defaults=dict(officer_id='DHO-001', region='Delhi NCR', designation='District Health Officer')
        )
        self.stdout.write(f'  ✅ 1 Health Officer created (password: officer123)')

        # ============ MEDICINES ============
        meds = [
            ('Paracetamol 500mg', 'Acetaminophen', 'tablet', 'Sun Pharma', '500mg', 15.00),
            ('Amoxicillin 500mg', 'Amoxicillin', 'capsule', 'Cipla', '500mg', 45.00),
            ('Omeprazole 20mg', 'Omeprazole', 'capsule', 'Dr. Reddy\'s', '20mg', 35.00),
            ('Cetirizine 10mg', 'Cetirizine HCl', 'tablet', 'Zydus', '10mg', 12.00),
            ('Azithromycin 500mg', 'Azithromycin', 'tablet', 'Cipla', '500mg', 85.00),
            ('Metformin 500mg', 'Metformin HCl', 'tablet', 'USV', '500mg', 25.00),
            ('Amlodipine 5mg', 'Amlodipine Besylate', 'tablet', 'Lupin', '5mg', 30.00),
            ('Pantoprazole 40mg', 'Pantoprazole Sodium', 'tablet', 'Alkem', '40mg', 40.00),
            ('Ibuprofen 400mg', 'Ibuprofen', 'tablet', 'Mankind', '400mg', 18.00),
            ('Cough Syrup', 'Dextromethorphan', 'syrup', 'Cipla', '100ml', 65.00),
            ('Dolo 650mg', 'Paracetamol', 'tablet', 'Micro Labs', '650mg', 30.00),
            ('Montair LC', 'Montelukast+Levocetirizine', 'tablet', 'Cipla', '10mg', 95.00),
            ('Vitamin D3 60K', 'Cholecalciferol', 'capsule', 'USV', '60000IU', 35.00),
            ('Rantac 150', 'Ranitidine', 'tablet', 'JB Chemicals', '150mg', 22.00),
            ('Betadine Ointment', 'Povidone Iodine', 'ointment', 'Win Medicare', '15g', 50.00),
        ]
        for name, generic, cat, mfg, strength, price in meds:
            Medicine.objects.get_or_create(
                name=name,
                defaults=dict(generic_name=generic, category=cat, manufacturer=mfg, strength=strength, price=price)
            )
        self.stdout.write(f'  ✅ 15 Medicines created')

        # ============ PHARMACY STOCK ============
        all_meds = Medicine.objects.all()
        for pharmacy in Pharmacy.objects.all():
            for med in all_meds:
                PharmacyStock.objects.get_or_create(
                    pharmacy=pharmacy, medicine=med, batch_number=f'B-{med.id:04d}',
                    defaults=dict(quantity=100, purchase_price=float(med.price) * 0.7,
                                  selling_price=float(med.price), reorder_level=15,
                                  expiry_date=timezone.now().date() + timedelta(days=365))
                )
        self.stdout.write(f'  ✅ Pharmacy stock initialized')

        # ============ SAMPLE APPOINTMENTS ============
        today = timezone.now().date()
        doctor1 = DoctorProfile.objects.first()
        patient1 = PatientProfile.objects.first()
        patient2 = PatientProfile.objects.all()[1] if PatientProfile.objects.count() > 1 else patient1
        if doctor1 and patient1:
            Appointment.objects.get_or_create(
                doctor=doctor1, patient=patient1, date=today, time_slot=time(10, 0),
                defaults=dict(hospital=doctor1.hospital, appointment_type='online', status='booked', symptoms='Chest pain and mild fever')
            )
            Appointment.objects.get_or_create(
                doctor=doctor1, patient=patient2, date=today, time_slot=time(10, 30),
                defaults=dict(hospital=doctor1.hospital, appointment_type='walkin', status='confirmed', symptoms='Headache and body ache')
            )
        self.stdout.write(f'  ✅ Sample appointments created')

        # ============ SUPERUSER ============
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@medflare.in', 'admin123', role='health_officer',
                                          first_name='Admin', last_name='MedFlare')
            self.stdout.write(f'  ✅ Superuser created (admin/admin123)')

        self.stdout.write(self.style.SUCCESS('\n🎉 Database seeded successfully!'))
        self.stdout.write(self.style.SUCCESS('\n📋 Login Credentials:'))
        self.stdout.write('  Admin:         admin / admin123')
        self.stdout.write('  Doctor:        dr_sharma / doctor123')
        self.stdout.write('  Patient:       patient_rahul / patient123')
        self.stdout.write('  Receptionist:  receptionist_1 / reception123')
        self.stdout.write('  Pharmacist:    pharmacist_1 / pharma123')
        self.stdout.write('  Officer:       officer_1 / officer123')
