"""
Water brand data model and storage.
"""

from typing import Dict, List, Optional
from datetime import datetime
import json
import os
import csv
from pathlib import Path

# Path to store water brands data
DATA_DIR = Path(__file__).parent.parent.parent / "data" / "water_brands"
DATA_FILE = DATA_DIR / "water_brands.json"
PROCESSED_DATA_FILE = Path(__file__).parent.parent.parent / "data" / "processed" / "cleaned_data.csv"


class WaterBrand:
    """Water brand model with all measurements."""
    
    def __init__(
        self,
        brand_name: str,
        pH: float,
        turbidity: float,
        conductivity: float,
        tds: float,
        hardness: float,
        chloride: float,
        sulfate: float,
        nitrate: float,
        temperature: float,
        water_type: Optional[str] = None,
        company: Optional[str] = None,
        source_location: Optional[str] = None,
        region: Optional[str] = None,
        brand_id: Optional[str] = None
    ):
        """Initialize a water brand with all measurements."""
        # Case insensitive ID generation to avoid duplicates
        self.brand_id = brand_id or f"brand_{abs(hash(brand_name.strip().lower())) % 1000000:06d}"
        self.brand_name = brand_name.strip()
        self.pH = pH
        self.turbidity = turbidity
        self.conductivity = conductivity
        self.tds = tds
        self.hardness = hardness
        self.chloride = chloride
        self.sulfate = sulfate
        self.nitrate = nitrate
        self.temperature = temperature
        self.water_type = water_type or "Mineral"
        self.company = company
        self.source_location = source_location
        self.region = region
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert water brand to dictionary."""
        return {
            'brand_id': self.brand_id,
            'brand_name': self.brand_name,
            'pH': self.pH,
            'turbidity': self.turbidity,
            'conductivity': self.conductivity,
            'TDS': self.tds,
            'hardness': self.hardness,
            'chloride': self.chloride,
            'sulfate': self.sulfate,
            'nitrate': self.nitrate,
            'temperature': self.temperature,
            'water_type': self.water_type,
            'company': self.company,
            'source_location': self.source_location,
            'region': self.region,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'WaterBrand':
        """Create WaterBrand from dictionary."""
        return cls(
            brand_name=data['brand_name'],
            pH=data['pH'],
            turbidity=data['turbidity'],
            conductivity=data['conductivity'],
            tds=data.get('TDS', data.get('tds')),
            hardness=data['hardness'],
            chloride=data['chloride'],
            sulfate=data['sulfate'],
            nitrate=data['nitrate'],
            temperature=data['temperature'],
            water_type=data.get('water_type'),
            company=data.get('company'),
            source_location=data.get('source_location'),
            region=data.get('region'),
            brand_id=data.get('brand_id')
        )


class WaterBrandStore:
    """Storage for water brands (file-based JSON storage)."""
    
    def __init__(self):
        """Initialize water brand store."""
        self.brands: Dict[str, WaterBrand] = {}
        self._ensure_data_dir()
        self._load_from_file()
    
    def _ensure_data_dir(self):
        """Ensure data directory exists."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def _load_from_file(self):
        """Load water brands and ensure Tunisian brands are seeded."""
        # 1. Load from cache if it exists
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for brand_data in data:
                        brand = WaterBrand.from_dict(brand_data)
                        self.brands[brand.brand_id] = brand
            except Exception as e:
                print(f"DEBUG Error loading cache: {e}")
        
        # 2. Always supplement with CSV/Core if data seems missing
        if PROCESSED_DATA_FILE.exists():
            try:
                with open(PROCESSED_DATA_FILE, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    added = 0
                    for row in reader:
                        name = row['Brand'].strip()
                        if not self.get_brand_by_name(name):
                            b = WaterBrand(brand_name=name, pH=7.2, turbidity=0.5, conductivity=400.0, tds=300.0,
                                           hardness=150.0, chloride=50.0, sulfate=40.0, nitrate=5.0, temperature=18.0,
                                           water_type=row.get('Water_Type', 'Mineral').strip(),
                                           company=row.get('Company', '').strip(), region=row.get('Region', '').strip())
                            self.brands[b.brand_id] = b
                            added += 1
                    
                    # Core Tunisian brands (Ensure these are always found)
                    for core_name in ["Sidi Ali", "Ain Saiss", "Oulmes", "Safia"]:
                        if not self.get_brand_by_name(core_name):
                            b = WaterBrand(brand_name=core_name, pH=7.5, turbidity=0.2, conductivity=420.0, 
                                           tds=350.0, hardness=150.0, chloride=45.0, sulfate=30.0, 
                                           nitrate=5.0, temperature=18.0, water_type="Mineral")
                            self.brands[b.brand_id] = b
                            added += 1
                    
                    if added > 0:
                        print(f"DEBUG: Added {added} brands from CSV/Core.")
                        self._save_to_file()
            except Exception as e:
                print(f"DEBUG Seed Error: {e}")

    def _save_to_file(self):
        """Save water brands to JSON file."""
        try:
            data = [brand.to_dict() for brand in self.brands.values()]
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving water brands: {e}")
    
    def add_brand(self, brand: WaterBrand) -> bool:
        """Add a new water brand and persist to cache and CSV."""
        if self.get_brand_by_name(brand.brand_name):
            return False
        
        # Add to in-memory store
        self.brands[brand.brand_id] = brand
        
        # Save to JSON cache
        self._save_to_file()
        
        # Append to processed CSV if it exists
        if PROCESSED_DATA_FILE.exists():
            try:
                with open(PROCESSED_DATA_FILE, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    # Mapping WaterBrand fields to CSV columns
                    # Brand,Water_Category,Water_Type,Type_Code,Bottling_Date,Company,Source_Location,Region,Authorized_Flow_Lps,Group,Physicochemical_Characteristics
                    writer.writerow([
                        brand.brand_name,
                        "1", # Default Category
                        brand.water_type,
                        brand.brand_id[:3].upper(), # Generate a short code
                        datetime.now().strftime('%Y-%m-%d'),
                        brand.company or "N/A",
                        brand.source_location or "N/A",
                        brand.region or "N/A",
                        "0",
                        "Added",
                        f"pH: {brand.pH}, TDS: {brand.tds}, Hardness: {brand.hardness}"
                    ])
                print(f"DEBUG: Appended '{brand.brand_name}' to {PROCESSED_DATA_FILE}")
            except Exception as e:
                print(f"DEBUG CSV Append Error: {e}")
                
        return True
    
    def get_brand_by_name(self, name: str) -> Optional[WaterBrand]:
        """Get water brand by name (case-insensitive)."""
        name_lower = name.strip().lower()
        for brand in self.brands.values():
            if brand.brand_name.lower() == name_lower:
                return brand
        return None
    
    def get_brand_by_id(self, brand_id: str) -> Optional[WaterBrand]:
        """Get water brand by ID."""
        return self.brands.get(brand_id)
    
    def search_by_characteristic(self, characteristic: str, value: float, operator: str = 'eq') -> List[WaterBrand]:
        """Search water brands by characteristic."""
        results = []
        char_lower = characteristic.lower()
        for brand in self.brands.values():
            brand_value = None
            if char_lower == 'ph': brand_value = brand.pH
            elif char_lower == 'turbidity': brand_value = brand.turbidity
            elif char_lower == 'conductivity': brand_value = brand.conductivity
            elif char_lower in ['tds', 'total_dissolved_solids']: brand_value = brand.tds
            elif char_lower == 'hardness': brand_value = brand.hardness
            elif char_lower == 'chloride': brand_value = brand.chloride
            elif char_lower == 'sulfate': brand_value = brand.sulfate
            elif char_lower == 'nitrate': brand_value = brand.nitrate
            elif char_lower == 'temperature': brand_value = brand.temperature
            
            if brand_value is not None:
                if operator == 'eq' and brand_value == value: results.append(brand)
                elif operator == 'gt' and brand_value > value: results.append(brand)
                elif operator == 'lt' and brand_value < value: results.append(brand)
                elif operator == 'gte' and brand_value >= value: results.append(brand)
                elif operator == 'lte' and brand_value <= value: results.append(brand)
        return results
    
    def get_all_brands(self) -> List[WaterBrand]:
        """Get all water brands."""
        return list(self.brands.values())


# Global water brand store instance
_water_brand_store = None

def get_water_brand_store() -> WaterBrandStore:
    """Get or create the global water brand store instance."""
    global _water_brand_store
    if _water_brand_store is None:
        _water_brand_store = WaterBrandStore()
    return _water_brand_store
