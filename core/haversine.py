"""
Haversine Formülü - İki koordinat arasındaki mesafeyi hesaplar
"""

import math
from typing import Tuple


def haversine_distance(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
    """
    İki coğrafi koordinat arasındaki mesafeyi Haversine formülü ile hesaplar.
    
    Haversine formülü, küresel yüzey üzerindeki iki nokta arasındaki
    en kısa mesafeyi (büyük daire mesafesi) hesaplar.
    
    Args:
        coord1: İlk koordinat (latitude, longitude)
        coord2: İkinci koordinat (latitude, longitude)
        
    Returns:
        Kilometre cinsinden mesafe
    """
    # Dünya'nın ortalama yarıçapı (km)
    R = 6371.0
    
    # Koordinatları radyana çevir
    lat1_rad = math.radians(coord1[0])
    lat2_rad = math.radians(coord2[0])
    lon1_rad = math.radians(coord1[1])
    lon2_rad = math.radians(coord2[1])
    
    # Farkları hesapla
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formülü
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    
    return distance


def calculate_total_distance(route: list, coordinates: list) -> float:
    """
    Verilen rotanın toplam mesafesini hesaplar.
    
    Args:
        route: Lokasyon indekslerinin sırası
        coordinates: Koordinat listesi [(lat, lng), ...]
        
    Returns:
        Toplam mesafe (km)
    """
    total = 0.0
    
    for i in range(len(route)):
        current = route[i]
        next_idx = route[(i + 1) % len(route)]  # Son noktadan ilk noktaya dönüş
        total += haversine_distance(coordinates[current], coordinates[next_idx])
    
    return total


if __name__ == "__main__":
    # Test
    ankara = (39.9334, 32.8597)
    istanbul = (41.0082, 28.9784)
    
    dist = haversine_distance(ankara, istanbul)
    print(f"Ankara - İstanbul arası mesafe: {dist:.2f} km")
