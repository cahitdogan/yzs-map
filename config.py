"""
ACO (Ant Colony Optimization) Parametre Ayarları
"""

# Varsayılan ACO Parametreleri
DEFAULT_ALPHA = 1.0  # Feromon önemi (α)
DEFAULT_BETA = 2.0   # Mesafe önemi (β) - Heuristik bilgi ağırlığı
DEFAULT_EVAPORATION_RATE = 0.5  # Buharlaşma oranı (ρ)
DEFAULT_ANT_COUNT = 20  # Karınca sayısı
DEFAULT_ITERATIONS = 100  # İterasyon sayısı
DEFAULT_Q = 100  # Feromon güncelleme sabiti

# Parametre Sınırları
MIN_ALPHA = 0.1
MAX_ALPHA = 5.0

MIN_BETA = 0.1
MAX_BETA = 10.0

MIN_EVAPORATION = 0.1
MAX_EVAPORATION = 0.9

MIN_ANTS = 5
MAX_ANTS = 100

MIN_ITERATIONS = 10
MAX_ITERATIONS = 500

# Harita Ayarları
MAP_CENTER = [39.9334, 32.8597]  # Ankara merkez koordinatları
MAP_ZOOM = 11
