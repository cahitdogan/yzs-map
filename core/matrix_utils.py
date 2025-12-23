"""
Mesafe Matrisi Yardımcı Fonksiyonları
"""

import numpy as np
from typing import List, Tuple
from .haversine import haversine_distance


def create_distance_matrix(coordinates: List[Tuple[float, float]]) -> np.ndarray:
    """
    Koordinat listesinden mesafe matrisi oluşturur.
    
    Args:
        coordinates: Koordinat listesi [(lat, lng), ...]
        
    Returns:
        NxN boyutunda mesafe matrisi
    """
    n = len(coordinates)
    matrix = np.zeros((n, n))
    
    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = haversine_distance(coordinates[i], coordinates[j])
    
    return matrix


def create_visibility_matrix(distance_matrix: np.ndarray) -> np.ndarray:
    """
    Mesafe matrisinden görünürlük (eta) matrisi oluşturur.
    eta[i][j] = 1 / distance[i][j]
    
    Görünürlük, feromonla birlikte karıncaların karar vermesinde kullanılır.
    Kısa mesafeler daha yüksek görünürlük değerine sahiptir.
    
    Args:
        distance_matrix: Mesafe matrisi
        
    Returns:
        Görünürlük matrisi
    """
    n = distance_matrix.shape[0]
    visibility = np.zeros_like(distance_matrix)
    
    for i in range(n):
        for j in range(n):
            if i != j and distance_matrix[i][j] > 0:
                visibility[i][j] = 1.0 / distance_matrix[i][j]
    
    return visibility


def initialize_pheromone_matrix(n: int, initial_value: float = 1.0) -> np.ndarray:
    """
    Feromon matrisini başlangıç değerleriyle oluşturur.
    
    Args:
        n: Matris boyutu (lokasyon sayısı)
        initial_value: Başlangıç feromon değeri
        
    Returns:
        NxN boyutunda feromon matrisi
    """
    pheromone = np.full((n, n), initial_value)
    np.fill_diagonal(pheromone, 0)  # Aynı noktaya feromon yok
    return pheromone


def get_matrix_statistics(matrix: np.ndarray) -> dict:
    """
    Matris istatistiklerini hesaplar.
    
    Args:
        matrix: Analiz edilecek matris
        
    Returns:
        İstatistik sözlüğü
    """
    # Sıfır olmayan değerleri al
    non_zero = matrix[matrix > 0]
    
    return {
        "min": np.min(non_zero) if len(non_zero) > 0 else 0,
        "max": np.max(non_zero) if len(non_zero) > 0 else 0,
        "mean": np.mean(non_zero) if len(non_zero) > 0 else 0,
        "std": np.std(non_zero) if len(non_zero) > 0 else 0,
        "total": np.sum(non_zero)
    }


if __name__ == "__main__":
    # Test
    test_coords = [
        (39.9334, 32.8597),  # Ankara
        (41.0082, 28.9784),  # İstanbul
        (38.4189, 27.1287),  # İzmir
    ]
    
    dist_matrix = create_distance_matrix(test_coords)
    print("Mesafe Matrisi:")
    print(dist_matrix)
    
    vis_matrix = create_visibility_matrix(dist_matrix)
    print("\nGörünürlük Matrisi:")
    print(vis_matrix)
    
    stats = get_matrix_statistics(dist_matrix)
    print(f"\nİstatistikler: {stats}")
