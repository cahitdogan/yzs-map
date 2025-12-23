"""
Karınca Kolonisi Optimizasyonu (ACO) Algoritması

Bu modül, Gezgin Satıcı Problemi (TSP) için ACO algoritmasını uygular.
"""

import numpy as np
from typing import List, Tuple, Callable
from dataclasses import dataclass
from .matrix_utils import (
    create_distance_matrix,
    create_visibility_matrix,
    initialize_pheromone_matrix
)


@dataclass
class ACOResult:
    """ACO algoritması sonuç sınıfı"""
    best_route: List[int]
    best_distance: float
    distance_history: List[float]
    iteration_best_distances: List[float]
    pheromone_matrix: np.ndarray


class AntColonyOptimizer:
    """
    Karınca Kolonisi Optimizasyonu (ACO) Sınıfı
    
    Gezgin Satıcı Problemi için ACO algoritmasını uygular.
    """
    
    def __init__(
        self,
        coordinates: List[Tuple[float, float]],
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation_rate: float = 0.5,
        ant_count: int = 20,
        iterations: int = 100,
        q: float = 100.0,
        start_index: int = 0
    ):
        """
        ACO algoritmasını başlatır.
        
        Args:
            coordinates: Ziyaret edilecek lokasyonların koordinatları
            alpha: Feromon önemi (α)
            beta: Mesafe önemi / heuristik bilgi ağırlığı (β)
            evaporation_rate: Feromon buharlaşma oranı (ρ)
            ant_count: Karınca sayısı
            iterations: İterasyon sayısı
            q: Feromon güncelleme sabiti
            start_index: Başlangıç noktası indeksi (genellikle 0 - Milli Eğitim)
        """
        self.coordinates = coordinates
        self.n = len(coordinates)
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.ant_count = ant_count
        self.iterations = iterations
        self.q = q
        self.start_index = start_index
        
        # Matrisleri oluştur
        self.distance_matrix = create_distance_matrix(coordinates)
        self.visibility_matrix = create_visibility_matrix(self.distance_matrix)
        self.pheromone_matrix = initialize_pheromone_matrix(self.n)
        
        # Sonuç takibi
        self.best_route = None
        self.best_distance = float('inf')
        self.distance_history = []
        self.iteration_best_distances = []
    
    def _select_next_city(
        self,
        current: int,
        visited: set,
        pheromone: np.ndarray
    ) -> int:
        """
        Rulet tekerleği seçimi ile sonraki şehri seçer.
        
        Args:
            current: Mevcut şehir indeksi
            visited: Ziyaret edilmiş şehirler kümesi
            pheromone: Feromon matrisi
            
        Returns:
            Seçilen sonraki şehir indeksi
        """
        unvisited = [i for i in range(self.n) if i not in visited]
        
        if not unvisited:
            return -1
        
        # Olasılıkları hesapla
        probabilities = []
        for j in unvisited:
            tau = pheromone[current][j] ** self.alpha
            eta = self.visibility_matrix[current][j] ** self.beta
            probabilities.append(tau * eta)
        
        # Normalize et
        total = sum(probabilities)
        if total == 0:
            return np.random.choice(unvisited)
        
        probabilities = [p / total for p in probabilities]
        
        # Rulet tekerleği seçimi
        return np.random.choice(unvisited, p=probabilities)
    
    def _construct_solution(self, pheromone: np.ndarray) -> Tuple[List[int], float]:
        """
        Bir karınca için çözüm (rota) oluşturur.
        
        Args:
            pheromone: Feromon matrisi
            
        Returns:
            (rota, mesafe) tuple'ı
        """
        visited = {self.start_index}
        route = [self.start_index]
        current = self.start_index
        
        while len(visited) < self.n:
            next_city = self._select_next_city(current, visited, pheromone)
            if next_city == -1:
                break
            route.append(next_city)
            visited.add(next_city)
            current = next_city
        
        # Toplam mesafeyi hesapla (başlangıç noktasına dönüş dahil)
        total_distance = 0.0
        for i in range(len(route)):
            from_city = route[i]
            to_city = route[(i + 1) % len(route)]
            total_distance += self.distance_matrix[from_city][to_city]
        
        return route, total_distance
    
    def _update_pheromones(
        self,
        pheromone: np.ndarray,
        all_routes: List[Tuple[List[int], float]]
    ) -> np.ndarray:
        """
        Feromon matrisini günceller.
        
        1. Buharlaşma: τ = (1 - ρ) * τ
        2. Feromon bırakma: Δτ = Q / L (L = rota uzunluğu)
        
        Args:
            pheromone: Mevcut feromon matrisi
            all_routes: Tüm karıncaların rotaları ve mesafeleri
            
        Returns:
            Güncellenmiş feromon matrisi
        """
        # Buharlaşma
        pheromone = pheromone * (1 - self.evaporation_rate)
        
        # Her karınca için feromon bırak
        for route, distance in all_routes:
            delta = self.q / distance
            for i in range(len(route)):
                from_city = route[i]
                to_city = route[(i + 1) % len(route)]
                pheromone[from_city][to_city] += delta
                pheromone[to_city][from_city] += delta  # Simetrik
        
        return pheromone
    
    def optimize(
        self,
        callback: Callable[[int, float, List[int]], None] = None
    ) -> ACOResult:
        """
        ACO algoritmasını çalıştırır.
        
        Args:
            callback: Her iterasyonda çağrılacak fonksiyon
                      (iteration, best_distance, best_route)
                      
        Returns:
            ACOResult nesnesi
        """
        self.best_route = None
        self.best_distance = float('inf')
        self.distance_history = []
        self.iteration_best_distances = []
        
        pheromone = self.pheromone_matrix.copy()
        
        for iteration in range(self.iterations):
            all_routes = []
            iteration_best_distance = float('inf')
            iteration_best_route = None
            
            # Her karınca için çözüm oluştur
            for _ in range(self.ant_count):
                route, distance = self._construct_solution(pheromone)
                all_routes.append((route, distance))
                
                # Bu iterasyonun en iyisini güncelle
                if distance < iteration_best_distance:
                    iteration_best_distance = distance
                    iteration_best_route = route
                
                # Global en iyiyi güncelle
                if distance < self.best_distance:
                    self.best_distance = distance
                    self.best_route = route.copy()
            
            # Feromon güncelle
            pheromone = self._update_pheromones(pheromone, all_routes)
            
            # Geçmişi kaydet
            self.distance_history.append(self.best_distance)
            self.iteration_best_distances.append(iteration_best_distance)
            
            # Callback çağır
            if callback:
                callback(iteration, self.best_distance, self.best_route)
        
        self.pheromone_matrix = pheromone
        
        return ACOResult(
            best_route=self.best_route,
            best_distance=self.best_distance,
            distance_history=self.distance_history,
            iteration_best_distances=self.iteration_best_distances,
            pheromone_matrix=self.pheromone_matrix
        )


def run_aco(
    coordinates: List[Tuple[float, float]],
    alpha: float = 1.0,
    beta: float = 2.0,
    evaporation_rate: float = 0.5,
    ant_count: int = 20,
    iterations: int = 100,
    start_index: int = 0,
    callback: Callable = None
) -> ACOResult:
    """
    ACO algoritmasını çalıştıran yardımcı fonksiyon.
    
    Args:
        coordinates: Lokasyon koordinatları
        alpha: Feromon önemi
        beta: Mesafe önemi
        evaporation_rate: Buharlaşma oranı
        ant_count: Karınca sayısı
        iterations: İterasyon sayısı
        start_index: Başlangıç noktası
        callback: İterasyon callback fonksiyonu
        
    Returns:
        ACOResult nesnesi
    """
    optimizer = AntColonyOptimizer(
        coordinates=coordinates,
        alpha=alpha,
        beta=beta,
        evaporation_rate=evaporation_rate,
        ant_count=ant_count,
        iterations=iterations,
        start_index=start_index
    )
    
    return optimizer.optimize(callback=callback)


if __name__ == "__main__":
    # Test
    test_coords = [
        (39.9334, 32.8597),  # Ankara
        (41.0082, 28.9784),  # İstanbul
        (38.4189, 27.1287),  # İzmir
        (39.7667, 30.5256),  # Eskişehir
        (37.0017, 35.3289),  # Adana
    ]
    
    print("ACO Algoritması Test Ediliyor...")
    print(f"Şehir sayısı: {len(test_coords)}")
    
    result = run_aco(
        coordinates=test_coords,
        ant_count=10,
        iterations=50,
        callback=lambda i, d, r: print(f"İterasyon {i+1}: En iyi mesafe = {d:.2f} km") if (i+1) % 10 == 0 else None
    )
    
    print(f"\nSonuç:")
    print(f"En iyi rota: {result.best_route}")
    print(f"En kısa mesafe: {result.best_distance:.2f} km")
