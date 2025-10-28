"""
Sample data generator for Zimbabwe Cadastral Database System
"""

import random
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import List, Dict, Any
import json
from shapely.geometry import Polygon, Point
from shapely.wkt import dumps as wkt_dumps

ZIMBABWE_SURNAMES = [
    "Moyo", "Ncube", "Dube", "Sibanda", "Chikwanha", "Mukamuri", "Mutasa", 
    "Zvobgo", "Mujuru", "Tsvangirai", "Mugabe", "Mnangagwa", "Chinamasa",
    "Matemadanda", "Mohadi", "Chombo", "Kasukuwere", "Mutapa", "Chiwenga",
    "Mpofu", "Mujuru", "Chigwedere", "Chiduwa", "Gwisai", "Zimondi"
]

ZIMBABWE_FIRST_NAMES = {
    'male': [
        "Emmerson", "Constantine", "Nelson", "Robert", "Morgan", "Welshman",
        "Patrick", "Simbarashe", "Tendai", "Farai", "Tafadzwa", "Panashe",
        "Takudzwa", "Tatenda", "Blessing", "Gift", "Praise", "Trust"
    ],
    'female': [
        "Grace", "Joice", "Thokozani", "Auxillia", "Priscah", "Monica",
        "Chipo", "Nyaradzo", "Rutendo", "Chiedza", "Vimbai", "Rumbidzai",
        "Tsitsi", "Shuvai", "Sithabile", "Fungai", "Charity", "Faith"
    ]
}

ZIMBABWE_COMPANIES = [
    "Econet Wireless Zimbabwe", "Delta Corporation", "Old Mutual Zimbabwe",
    "CBZ Holdings", "Innscor Africa", "Seedco International", "TN Holdings",
    "Dawn Properties", "ZB Financial Holdings", "Hippo Valley Estates",
    "Triangle Limited", "Ariston Holdings", "CFI Holdings", "National Foods",
    "Blue Ribbon Industries", "Meikles Limited", "Rainbow Tourism Group",
    "Zimbabwe Mining Development Corporation", "Agricultural Development Corporation",
    "Industrial Development Corporation"
]

HARARE_SUBURBS = [
    "Borrowdale", "Avondale", "Mount Pleasant", "Highlands", "Chisipite",
    "Greystone Park", "Newlands", "Marlborough", "Glen Lorne", "Ballantyne Park",
    "Alexandra Park", "Belgravia", "Eastlea", "Greendale", "Hatfield",
    "Hillside", "Msasa", "Workington", "Waterfalls", "Southerton",
    "Graniteside", "Ardbennie", "Belvedere", "Mabelreign", "Kambuzuma"
]

BULAWAYO_SUBURBS = [
    "Suburbs", "Kumalo", "Nketa", "Tshabalala", "Cowdray Park", "Luveve",
    "Emakhandeni", "Nkulumane", "Entumbane", "Magwegwe", "Mpopoma",
    "Pelandaba", "Sizinda", "Njube", "Queens Park", "Hillside"
]

LAND_USE_TYPES = [
    {"code": "RES_HD", "name": "High Density Residential", "category": "RESIDENTIAL"},
    {"code": "RES_MD", "name": "Medium Density Residential", "category": "RESIDENTIAL"},
    {"code": "RES_LD", "name": "Low Density Residential", "category": "RESIDENTIAL"},
    {"code": "COM_CBD", "name": "Central Business District", "category": "COMMERCIAL"},
    {"code": "COM_LOCAL", "name": "Local Commercial", "category": "COMMERCIAL"},
    {"code": "IND_LI", "name": "Light Industrial", "category": "INDUSTRIAL"},
    {"code": "IND_HI", "name": "Heavy Industrial", "category": "INDUSTRIAL"},
    {"code": "AGR_A1", "name": "A1 Resettlement Farm", "category": "AGRICULTURAL"},
    {"code": "AGR_A2", "name": "A2 Commercial Farm", "category": "AGRICULTURAL"},
    {"code": "GOV", "name": "Government/Public", "category": "INSTITUTIONAL"}
]

def generate_random_polygon(center_lat: float, center_lon: float, avg_size_hectares: float = 0.5) -> str:
    """Generate a random polygon around a center point"""
    size_deg = (avg_size_hectares ** 0.5) * 0.001
    
    offsets = []
    num_points = random.randint(4, 8)
    
    for i in range(num_points):
        angle = (i / num_points) * 2 * 3.14159
        radius = size_deg * (0.5 + random.random() * 0.5)
        lat_offset = radius * random.uniform(0.8, 1.2) * (1 if random.random() > 0.5 else -1)
        lon_offset = radius * random.uniform(0.8, 1.2) * (1 if random.random() > 0.5 else -1)
        
        offsets.append((center_lat + lat_offset, center_lon + lon_offset))
    
    offsets.append(offsets[0])
    
    polygon = Polygon([(lon, lat) for lat, lon in offsets])
    return wkt_dumps(polygon)

def generate_owners(num_owners: int = 50) -> List[Dict[str, Any]]:
    """Generate sample owners data"""
    owners = []
    
    for i in range(num_owners):
        owner_type = random.choices(["INDIVIDUAL", "COMPANY", "GOVERNMENT", "TRUST"], weights=[70, 20, 5, 5])[0]
        
        if owner_type == "INDIVIDUAL":
            gender = random.choice(['male', 'female'])
            first_name = random.choice(ZIMBABWE_FIRST_NAMES[gender])
            last_name = random.choice(ZIMBABWE_SURNAMES)
            company_name = None
            national_id = f"{random.randint(50, 99)}-{random.randint(100000, 999999)}{random.choice(['X', 'Y', 'Z'])}{random.randint(10, 99)}"
            company_registration = None
        else:
            first_name = last_name = None
            if owner_type == "COMPANY":
                company_name = random.choice(ZIMBABWE_COMPANIES)
            elif owner_type == "GOVERNMENT":
                company_name = f"Ministry of {random.choice(['Lands', 'Agriculture', 'Local Government', 'Transport'])}"
            else:
                company_name = f"{random.choice(ZIMBABWE_SURNAMES)} Family Trust"
            
            national_id = None
            company_registration = f"CR{random.randint(1000, 9999)}/{random.randint(2000, 2024)}"
        
        owners.append({
            'owner_type': owner_type,
            'first_name': first_name,
            'last_name': last_name,
            'company_name': company_name,
            'national_id': national_id,
            'company_registration': company_registration,
            'postal_address': f"P.O. Box {random.randint(1000, 9999)}, {random.choice(['Harare', 'Bulawayo', 'Mutare', 'Gweru'])}",
            'physical_address': f"{random.randint(1, 100)} {random.choice(['Road', 'Avenue', 'Street', 'Close'])}, {random.choice(HARARE_SUBURBS + BULAWAYO_SUBURBS)}",
            'phone_number': f"+263{random.choice(['77', '78', '71', '73'])}{random.randint(1000000, 9999999)}",
            'email': f"{(first_name or company_name or 'owner').lower().replace(' ', '.')}@{random.choice(['gmail.com', 'yahoo.com', 'outlook.com', 'company.co.zw'])}",
            'nationality': 'Zimbabwean',
            'status': 'ACTIVE'
        })
    
    return owners

def generate_surveyors(num_surveyors: int = 10) -> List[Dict[str, Any]]:
    """Generate sample surveyors data"""
    surveyors = []
    
    surveyor_companies = [
        "Surveying Services Zimbabwe", "Professional Land Surveyors", 
        "Zimbabwe Survey Consultants", "Precision Surveys", "Land Mapping Solutions",
        "Cadastral Surveys Zimbabwe", "Geodetic Services", "Survey Solutions",
        "Professional Survey Partnership", "Zimbabwe Land Surveys"
    ]
    
    for i in range(num_surveyors):
        first_name = random.choice(ZIMBABWE_FIRST_NAMES['male'])
        last_name = random.choice(ZIMBABWE_SURNAMES)
        
        surveyors.append({
            'registration_number': f"LS{random.randint(100, 999)}",
            'first_name': first_name,
            'last_name': last_name,
            'company_name': random.choice(surveyor_companies),
            'license_type': random.choice(['LAND_SURVEYOR', 'MINE_SURVEYOR']),
            'license_expiry_date': date.today() + timedelta(days=random.randint(30, 1095)),
            'contact_phone': f"+263{random.choice(['77', '78', '71'])}{random.randint(1000000, 9999999)}",
            'contact_email': f"{first_name.lower()}.{last_name.lower()}@surveys.co.zw",
            'physical_address': f"{random.randint(1, 50)} {random.choice(['Road', 'Avenue', 'Street'])}, {random.choice(['Harare', 'Bulawayo', 'Gweru', 'Mutare'])}",
            'is_active': True
        })
    
    return surveyors

def generate_administrative_units() -> List[Dict[str, Any]]:
    """Generate administrative units for Zimbabwe"""
    units = []
    
    provinces = [
        "Harare", "Bulawayo", "Manicaland", "Mashonaland Central",
        "Mashonaland East", "Mashonaland West", "Masvingo",
        "Matabeleland North", "Matabeleland South", "Midlands"
    ]
    
    for i, province in enumerate(provinces):
        units.append({
            'unit_code': province[:3].upper(),
            'unit_name': province,
            'unit_type': 'PROVINCE',
            'parent_unit_id': None,
            'population': random.randint(100000, 2000000),
            'area_km2': random.randint(5000, 40000),
            'is_active': True
        })
    
    cities = [
        {"name": "City of Harare", "parent": "Harare"},
        {"name": "City of Bulawayo", "parent": "Bulawayo"},
        {"name": "Mutare Municipality", "parent": "Manicaland"},
        {"name": "Gweru Municipality", "parent": "Midlands"}
    ]
    
    for city in cities:
        units.append({
            'unit_code': city['name'][:6].upper().replace(' ', '_'),
            'unit_name': city['name'],
            'unit_type': 'MUNICIPALITY',
            'parent_unit_id': None,
            'population': random.randint(50000, 500000),
            'area_km2': random.randint(100, 1000),
            'is_active': True
        })
    
    return units

def generate_parcels(num_parcels: int = 100, owners: List[Dict] = None, surveyors: List[Dict] = None) -> List[Dict[str, Any]]:
    """Generate sample parcels data"""
    parcels = []
    
    harare_center = (-17.8292, 31.0522)
    bulawayo_center = (-20.1678, 28.5906)
    
    areas = HARARE_SUBURBS + BULAWAYO_SUBURBS
    
    for i in range(num_parcels):
        if i < num_parcels // 2:
            center = harare_center
            suburb = random.choice(HARARE_SUBURBS)
            parcel_prefix = "HRE"
        else:
            center = bulawayo_center
            suburb = random.choice(BULAWAYO_SUBURBS)
            parcel_prefix = "BUL"
        
        lat_offset = random.uniform(-0.1, 0.1)
        lon_offset = random.uniform(-0.1, 0.1)
        parcel_center = (center[0] + lat_offset, center[1] + lon_offset)
        
        land_use = random.choice(LAND_USE_TYPES)
        
        if land_use['category'] == 'RESIDENTIAL':
            if 'HD' in land_use['code']:
                area_hectares = random.uniform(0.01, 0.05)
            elif 'MD' in land_use['code']:
                area_hectares = random.uniform(0.05, 0.2)
            else:
                area_hectares = random.uniform(0.2, 1.0)
        elif land_use['category'] == 'COMMERCIAL':
            area_hectares = random.uniform(0.1, 2.0)
        elif land_use['category'] == 'INDUSTRIAL':
            area_hectares = random.uniform(1.0, 10.0)
        elif land_use['category'] == 'AGRICULTURAL':
            if 'A1' in land_use['code']:
                area_hectares = random.uniform(5.0, 50.0)
            else:
                area_hectares = random.uniform(50.0, 500.0)
        else:
            area_hectares = random.uniform(0.1, 5.0)
        
        parcel_number = f"{parcel_prefix}/{str(i+1).zfill(3)}/{random.randint(2020, 2024)}"
        stand_number = f"Stand {random.randint(1, 9999)}" if random.random() > 0.3 else None
        
        parcels.append({
            'parcel_number': parcel_number,
            'stand_number': stand_number,
            'suburb_township': suburb,
            'administrative_unit_id': None,
            'land_use_type_id': None,
            'area_hectares': round(Decimal(str(area_hectares)), 4),
            'title_deed_number': f"TD{random.randint(10000, 99999)}/{random.randint(2015, 2024)}",
            'survey_plan_id': None,
            'geometry': generate_random_polygon(parcel_center[0], parcel_center[1], area_hectares),
            'status': random.choices(['ACTIVE', 'SUBDIVIDED', 'CONSOLIDATED'], weights=[90, 8, 2])[0],
            'land_use_type': land_use['name'],
            'land_use_category': land_use['category']
        })
    
    return parcels

def generate_survey_plans(num_plans: int = 30, surveyors: List[Dict] = None) -> List[Dict[str, Any]]:
    """Generate sample survey plans"""
    plans = []
    
    purposes = [
        "NEW_SURVEY", "SUBDIVISION", "BOUNDARY_RECTIFICATION", 
        "CONSOLIDATION", "RESURVEY", "CADASTRAL_UPDATE"
    ]
    
    authorities = [
        "Surveyor General Zimbabwe", "City of Harare Planning Department",
        "Bulawayo City Council", "Ministry of Lands"
    ]
    
    for i in range(num_plans):
        survey_date = datetime.now().date() - timedelta(days=random.randint(30, 1095))
        
        plans.append({
            'plan_number': f"SP{random.randint(1000, 9999)}/{survey_date.year}",
            'surveyor_id': None,
            'survey_date': survey_date,
            'survey_purpose': random.choice(purposes),
            'coordinate_system': 'UTM35S',
            'datum': 'WGS84',
            'scale_ratio': random.choice(['1:500', '1:1000', '1:2000', '1:5000']),
            'approval_date': survey_date + timedelta(days=random.randint(15, 90)),
            'approval_authority': random.choice(authorities),
            'plan_file_path': f"/plans/{survey_date.year}/SP{random.randint(1000, 9999)}.pdf",
            'notes': random.choice([
                "Survey completed according to specifications",
                "Boundary beacons established",
                "All measurements verified",
                "Plan approved subject to minor corrections",
                None
            ]),
            'status': random.choices(['APPROVED', 'DRAFT', 'SUPERSEDED'], weights=[70, 20, 10])[0]
        })
    
    return plans

def generate_parcel_ownership(parcels: List[Dict], owners: List[Dict]) -> List[Dict[str, Any]]:
    """Generate parcel ownership relationships"""
    ownerships = []
    
    acquisition_methods = [
        "PURCHASE", "INHERITANCE", "ALLOCATION", "GIFT", "TRANSFER", "GOVERNMENT_GRANT"
    ]
    
    for i, parcel in enumerate(parcels):
        num_owners = random.choices([1, 2, 3], weights=[80, 15, 5])[0]
        
        selected_owners = random.sample(owners, min(num_owners, len(owners)))
        
        for j, owner in enumerate(selected_owners):
            if num_owners == 1:
                ownership_percentage = Decimal('100.00')
                ownership_type = 'SOLE'
            else:
                if j == 0:
                    ownership_percentage = Decimal('50.00')
                else:
                    ownership_percentage = Decimal(str(50.0 / (num_owners - 1)))
                ownership_type = 'JOINT'
            
            acquisition_date = datetime.now().date() - timedelta(days=random.randint(30, 3650))
            
            ownerships.append({
                'parcel_id': i + 1,
                'owner_id': owners.index(owner) + 1,
                'ownership_type': ownership_type,
                'ownership_percentage': ownership_percentage,
                'acquisition_date': acquisition_date,
                'acquisition_method': random.choice(acquisition_methods),
                'acquisition_value': random.randint(10000, 500000) if random.random() > 0.3 else None,
                'transfer_date': None,
                'is_current': True,
                'notes': None
            })
    
    return ownerships

def export_sample_data_to_json(output_dir: str = "data/sample"):
    """Export all sample data to JSON files"""
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    owners = generate_owners(100)
    surveyors = generate_surveyors(15)
    admin_units = generate_administrative_units()
    parcels = generate_parcels(200, owners, surveyors)
    survey_plans = generate_survey_plans(50, surveyors)
    ownerships = generate_parcel_ownership(parcels, owners)
    
    datasets = {
        'owners.json': owners,
        'surveyors.json': surveyors,
        'administrative_units.json': admin_units,
        'land_use_types.json': LAND_USE_TYPES,
        'parcels.json': parcels,
        'survey_plans.json': survey_plans,
        'parcel_ownership.json': ownerships
    }
    
    for filename, data in datasets.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str, ensure_ascii=False)
        print(f"Exported {len(data)} records to {filepath}")

if __name__ == "__main__":
    print("Generating Zimbabwe Cadastral Sample Data...")
    export_sample_data_to_json()
    print("Sample data generation complete!")