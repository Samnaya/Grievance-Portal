import os
import django

# 1. Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

# 2. Import your database models
from grievances.models import Department, IssueCategory, Location
from users.models import CustomUser

def seed_data():
    print("🌱 Seeding database with master data...")

    # --- 0. CLEANUP OLD DUPLICATES ---
    IssueCategory.objects.filter(name="Other (Please describe below)").delete()
    print("🧹 Cleaned up duplicate 'Other' categories")

    # --- 1. ADD LOCATIONS ---
    locations = [
        {'state': 'Kerala', 'district': 'Thiruvananthapuram', 'pincode': '695001'},
        {'state': 'Kerala', 'district': 'Kollam', 'pincode': '691001'},
        {'state': 'Kerala', 'district': 'Pathanamthitta', 'pincode': '689645'},
        {'state': 'Kerala', 'district': 'Alappuzha', 'pincode': '688001'},
        {'state': 'Kerala', 'district': 'Kottayam', 'pincode': '686001'},
        {'state': 'Kerala', 'district': 'Idukki', 'pincode': '685602'},
        {'state': 'Kerala', 'district': 'Ernakulam', 'pincode': '682011'},
        {'state': 'Kerala', 'district': 'Thrissur', 'pincode': '680001'},
        {'state': 'Kerala', 'district': 'Palakkad', 'pincode': '678001'},
        {'state': 'Kerala', 'district': 'Malappuram', 'pincode': '676505'},
        {'state': 'Kerala', 'district': 'Kozhikode', 'pincode': '673001'},
        {'state': 'Kerala', 'district': 'Wayanad', 'pincode': '673121'},
        {'state': 'Kerala', 'district': 'Kannur', 'pincode': '670001'},
        {'state': 'Kerala', 'district': 'Kasaragod', 'pincode': '671121'},
    ]
    for loc_data in locations:
        Location.objects.get_or_create(**loc_data)
    print(f"✅ Added/Verified {len(locations)} Locations")

    # --- 2. ADD DEPARTMENTS & THEIR CATEGORIES ---
    departments_data = {
        "Water Authority": [
            "No Water Supply",
            "Contaminated/Dirty Water",
            "Broken Water Pipeline",
            "Sewerage Leakage"
        ],
        "Electricity Board": [
            "Frequent Power Outages",
            "Dangerous Fallen Power Line",
            "Voltage Fluctuation",
            "Faulty Transformer"
        ],
        "Public Works Department (PWD)": [
            "Dangerous Potholes",
            "Damaged Bridge/Overpass",
            "Severe Waterlogging on Road",
            "Road Construction Delay"
        ],
        "Municipal Corporation": [
            "Waste/Garbage Accumulation",
            "Street Lights Not Working",
            "Stray Dog/Animal Menace",
            "Public Toilet Unhygienic"
        ],
        # Catch-all department for completely unknown issues
        "Central Administration (Dispatch)": [
            "Multiple Combined Issues",
            "Corruption / Bribery Complaint",
            "Other (Please describe below)"
        ]
    }

    for dept_name, categories in departments_data.items():
        department, created = Department.objects.get_or_create(
            name=dept_name,
            defaults={'description': f"Handles issues related to {dept_name}"}
        )
        for cat_name in categories:
            IssueCategory.objects.get_or_create(name=cat_name, department=department)
            
    print(f"✅ Added/Verified Departments and their Issue Categories")

    # --- 3. AUTO-GENERATE DEPARTMENT OFFICIAL ACCOUNTS ---
    print("\n👤 Generating default Official accounts for each department...")
    for dept in Department.objects.all():
        # Create a simple username (e.g., "Water_Official" or "Public_Official")
        base_username = dept.name.split()[0] + "_Official"
        default_password = "Password@123"
        
        # Check if this user already exists to avoid crashing
        if not CustomUser.objects.filter(username=base_username).exists():
            CustomUser.objects.create_user(
                username=base_username,
                password=default_password,
                role='OFFICIAL',
                department=dept
            )
            print(f"   [CREATED] Username: {base_username} | Password: {default_password} | Dept: {dept.name}")
        else:
            print(f"   [EXISTS] Username: {base_username} already exists.")

    print("\n🎉 Database seeding complete! You can now log in with the official accounts above.")

if __name__ == '__main__':
    seed_data()

def seed_location_coords():
    """Add GPS centroids to each Kerala district Location record."""
    from grievances.models import Location
    coords = {
        'Thiruvananthapuram': (8.5241, 76.9366),
        'Kollam':             (8.8932, 76.6141),
        'Pathanamthitta':     (9.2648, 76.7870),
        'Alappuzha':          (9.4981, 76.3388),
        'Kottayam':           (9.5916, 76.5222),
        'Idukki':             (9.9189, 76.9730),
        'Ernakulam':          (9.9816, 76.2999),
        'Thrissur':           (10.5276, 76.2144),
        'Palakkad':           (10.7867, 76.6548),
        'Malappuram':         (11.0510, 76.0711),
        'Kozhikode':          (11.2588, 75.7804),
        'Wayanad':            (11.6854, 76.1320),
        'Kannur':             (11.8745, 75.3704),
        'Kasaragod':          (12.4996, 74.9869),
    }
    updated = 0
    for loc in Location.objects.all():
        if loc.district in coords:
            loc.latitude, loc.longitude = coords[loc.district]
            loc.save(update_fields=['latitude', 'longitude'])
            updated += 1
    print(f"✅ Updated GPS coordinates for {updated} locations")


if __name__ == '__main__':
    seed_data()
    seed_location_coords()
