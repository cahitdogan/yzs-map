"""
Ankara İli Milli Eğitim Müdürlüğü ve Okulların Koordinat Verileri

Koordinatlar Google Maps Geocoding API'den çekilir.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Koordinat önbelleği - API'den alınan koordinatları saklar
_coordinates_cache = {}
_initialized = False

# Ankara ilindeki lokasyonlar (Milli Eğitim Müdürlüğü + 15 Okul)
# Koordinatlar API'den çekilecek, varsayılan olarak None
LOCATIONS = {
    "Ankara İl Milli Eğitim Müdürlüğü": {
        "address": "Ankara İl Milli Eğitim Müdürlüğü, Çankaya, Ankara",
        "lat": None,
        "lng": None,
        "type": "headquarters"
    },
    "Atatürk Anadolu Lisesi": {
        "address": "Atatürk Anadolu Lisesi, Çankaya, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Gazi Anadolu Lisesi": {
        "address": "Gazi Anadolu Lisesi, Yenimahalle, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Hacettepe Üniversitesi Vakfı Özel Lisesi": {
        "address": "Hacettepe Vakfı Lisesi, Çankaya, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Keçiören Anadolu Lisesi": {
        "address": "Keçiören Anadolu Lisesi, Keçiören, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Mamak Anadolu Lisesi": {
        "address": "Mamak Anadolu Lisesi, Mamak, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Etimesgut Anadolu Lisesi": {
        "address": "Etimesgut Anadolu Lisesi, Etimesgut, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Sincan Anadolu Lisesi": {
        "address": "Sincan Anadolu Lisesi, Sincan, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Pursaklar Anadolu Lisesi": {
        "address": "Pursaklar Anadolu Lisesi, Pursaklar, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Altındağ Anadolu Lisesi": {
        "address": "Altındağ Anadolu Lisesi, Altındağ, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Polatlı Anadolu Lisesi": {
        "address": "Polatlı Anadolu Lisesi, Polatlı, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Beypazarı Anadolu Lisesi": {
        "address": "Beypazarı Anadolu Lisesi, Beypazarı, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Çubuk Anadolu Lisesi": {
        "address": "Çubuk Anadolu Lisesi, Çubuk, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Gölbaşı Anadolu Lisesi": {
        "address": "Gölbaşı Anadolu Lisesi, Gölbaşı, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Haymana Anadolu Lisesi": {
        "address": "Haymana Anadolu Lisesi, Haymana, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    },
    "Kahramankazan Anadolu Lisesi": {
        "address": "Kahramankazan Anadolu Lisesi, Kahramankazan, Ankara",
        "lat": None,
        "lng": None,
        "type": "school"
    }
}


def get_coordinates_from_google(address: str) -> tuple:
    """
    Google Maps Geocoding API kullanarak adres koordinatlarını çeker.
    
    Args:
        address: Koordinatı alınacak adres
        
    Returns:
        (latitude, longitude) tuple'ı veya None
    """
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    
    if not api_key or api_key == "your_api_key_here":
        print("⚠️ GOOGLE_MAPS_API_KEY tanımlanmamış!")
        return None
    
    base_url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        "address": address,
        "key": api_key
    }
    
    try:
        response = requests.get(base_url, params=params)
        data = response.json()
        
        if data["status"] == "OK":
            location = data["results"][0]["geometry"]["location"]
            return (location["lat"], location["lng"])
        else:
            print(f"Geocoding hatası ({address}): {data['status']}")
            return None
    except Exception as e:
        print(f"API isteği hatası ({address}): {e}")
        return None


def initialize_coordinates():
    """
    Uygulama başlatıldığında tüm koordinatları API'den çeker.
    Bu fonksiyon sadece bir kez çalışır.
    
    Returns:
        bool: Başarılı olursa True, aksi halde False
    """
    global _initialized
    
    if _initialized:
        return True
    
    print("📍 Koordinatlar Google Maps API'den çekiliyor...")
    updated_count = 0
    failed_count = 0
    
    for name, info in LOCATIONS.items():
        coords = get_coordinates_from_google(info["address"])
        if coords:
            LOCATIONS[name]["lat"] = coords[0]
            LOCATIONS[name]["lng"] = coords[1]
            updated_count += 1
            print(f"  ✓ {name}: ({coords[0]:.6f}, {coords[1]:.6f})")
        else:
            failed_count += 1
            print(f"  ✗ {name}: Koordinat alınamadı!")
    
    print(f"\n📊 Sonuç: {updated_count} başarılı, {failed_count} başarısız")
    
    if failed_count > 0:
        print("⚠️ Bazı koordinatlar alınamadı. Lütfen API anahtarınızı kontrol edin.")
        return False
    
    _initialized = True
    return True


def update_coordinates_from_api():
    """
    Tüm lokasyonların koordinatlarını Google Maps API'den günceller.
    (Mevcut koordinatları yeniden çeker)
    """
    global _initialized
    _initialized = False
    return initialize_coordinates()


def is_initialized():
    """
    Koordinatların yüklenip yüklenmediğini kontrol eder.
    
    Returns:
        bool: Koordinatlar yüklendiyse True
    """
    return _initialized


def get_location_list():
    """
    Lokasyon listesini döndürür.
    
    Returns:
        Liste formatında [(isim, lat, lng, tip), ...]
    """
    if not _initialized:
        initialize_coordinates()
    
    return [
        (name, info["lat"], info["lng"], info["type"])
        for name, info in LOCATIONS.items()
    ]


def get_coordinates_array():
    """
    Koordinatları numpy array için uygun formatta döndürür.
    
    Returns:
        Liste formatında [(lat, lng), ...]
    """
    if not _initialized:
        initialize_coordinates()
    
    return [(info["lat"], info["lng"]) for info in LOCATIONS.values()]


def get_location_names():
    """
    Lokasyon isimlerini liste olarak döndürür.
    """
    return list(LOCATIONS.keys())


if __name__ == "__main__":
    print("Koordinatlar API'den çekiliyor...\n")
    success = initialize_coordinates()
    
    if success:
        print("\n✅ Tüm koordinatlar başarıyla yüklendi!")
        print("\nLokasyonlar:")
        for name, info in LOCATIONS.items():
            print(f"  {name}: ({info['lat']}, {info['lng']})")
    else:
        print("\n❌ Koordinatlar yüklenemedi!")
