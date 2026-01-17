
import os
import sys

# Ensure project root is in path
project_root = os.path.abspath(os.path.join(os.getcwd()))
if project_root not in sys.path:
    sys.path.append(project_root)

def test_system():
    # 1. Test JWT
    try:
        import jwt
        has_encode = hasattr(jwt, 'encode')
        print(f"--- JWT Check ---")
        print(f"JWT File: {jwt.__file__}")
        print(f"Has encode attribute: {has_encode}")
        if not has_encode:
            print("❌ STICKY ISSUE: jwt.encode still missing.")
            print(f"Available attributes: {dir(jwt)}")
        else:
            print("✅ JWT SUCCESS: jwt.encode is available.")
    except Exception as e:
        print(f"❌ JWT Error: {e}")

    # 2. Test Brand Seeding
    try:
        from app.models.water_brand import get_water_brand_store
        store = get_water_brand_store()
        brands = store.get_all_brands()
        print(f"\n--- Brand Store Check ---")
        print(f"Total brands in store: {len(brands)}")
        
        # Test specific search
        test_names = ["Sidi Ali", "Safia_1", "Safia 1", "Ain Saiss"]
        for name in test_names:
            brand = store.get_brand_by_name(name)
            if brand:
                print(f"✅ Found brand: '{name}' as '{brand.brand_name}'")
            else:
                print(f"❌ Brand NOT found: '{name}'")
    except Exception as e:
        print(f"❌ Brand Store Error: {e}")

if __name__ == "__main__":
    test_system()
