"""
Görselleştirme Modülü - Rota ve Yakınsama Grafikleri
"""

import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from typing import List, Tuple, Optional
import os

# Backend ayarı (Streamlit için)
matplotlib.use('Agg')

# Türkçe karakter desteği
plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

# Renk paleti
COLORS = {
    'primary': '#2563eb',      # Mavi
    'secondary': '#10b981',    # Yeşil
    'accent': '#f59e0b',       # Turuncu
    'danger': '#ef4444',       # Kırmızı
    'background': '#1e293b',   # Koyu arka plan
    'surface': '#334155',      # Yüzey rengi
    'text': '#f8fafc',         # Açık metin
    'grid': '#475569'          # Grid rengi
}


def plot_route(
    coordinates: List[Tuple[float, float]],
    route: List[int],
    location_names: List[str],
    title: str = "Optimum Rota",
    save_path: str = "figure/rota.png",
    figsize: Tuple[int, int] = (12, 10),
    show_arrows: bool = True
) -> plt.Figure:
    """
    En kısa rotayı 2D grafik üzerinde çizer.
    
    Args:
        coordinates: Lokasyon koordinatları [(lat, lng), ...]
        route: Optimum rota (indeks listesi)
        location_names: Lokasyon isimleri
        title: Grafik başlığı
        save_path: Kayıt yolu
        figsize: Grafik boyutu
        show_arrows: Ok gösterimi
        
    Returns:
        Matplotlib Figure nesnesi
    """
    fig, ax = plt.subplots(figsize=figsize, facecolor=COLORS['background'])
    ax.set_facecolor(COLORS['background'])
    
    # Tüm noktaları çiz
    lats = [coord[0] for coord in coordinates]
    lngs = [coord[1] for coord in coordinates]
    
    # Başlangıç noktası (Milli Eğitim Müdürlüğü)
    ax.scatter(
        lngs[route[0]], lats[route[0]],
        c=COLORS['danger'], s=300, zorder=5,
        marker='*', label='Milli Eğitim Müdürlüğü',
        edgecolors='white', linewidths=2
    )
    
    # Diğer noktalar (Okullar)
    for i, idx in enumerate(route[1:], 1):
        ax.scatter(
            lngs[idx], lats[idx],
            c=COLORS['primary'], s=150, zorder=4,
            marker='o', edgecolors='white', linewidths=1.5
        )
        # Sıra numarası
        ax.annotate(
            str(i),
            (lngs[idx], lats[idx]),
            fontsize=10, fontweight='bold',
            ha='center', va='center',
            color='white', zorder=6
        )
    
    # Rotayı çiz
    route_with_return = route + [route[0]]  # Başlangıç noktasına dönüş
    
    for i in range(len(route_with_return) - 1):
        from_idx = route_with_return[i]
        to_idx = route_with_return[i + 1]
        
        x = [lngs[from_idx], lngs[to_idx]]
        y = [lats[from_idx], lats[to_idx]]
        
        if show_arrows:
            # Ok ile çiz
            ax.annotate(
                '',
                xy=(lngs[to_idx], lats[to_idx]),
                xytext=(lngs[from_idx], lats[from_idx]),
                arrowprops=dict(
                    arrowstyle='-|>',
                    color=COLORS['secondary'],
                    lw=2.5,
                    mutation_scale=15
                ),
                zorder=3
            )
        else:
            ax.plot(x, y, color=COLORS['secondary'], linewidth=2.5, zorder=3)
    
    # Lokasyon isimlerini ekle
    for i, (lat, lng) in enumerate(coordinates):
        name = location_names[i] if i < len(location_names) else f"Nokta {i}"
        # İsmi kısalt
        short_name = name[:25] + "..." if len(name) > 25 else name
        
        offset_y = 0.015 if i % 2 == 0 else -0.02
        ax.annotate(
            short_name,
            (lng, lat + offset_y),
            fontsize=8,
            ha='center',
            color=COLORS['text'],
            alpha=0.9,
            zorder=7
        )
    
    # Grafik düzenlemeleri
    ax.set_xlabel('Boylam (Longitude)', fontsize=12, color=COLORS['text'])
    ax.set_ylabel('Enlem (Latitude)', fontsize=12, color=COLORS['text'])
    ax.set_title(title, fontsize=16, fontweight='bold', color=COLORS['text'], pad=20)
    
    ax.tick_params(colors=COLORS['text'])
    ax.spines['bottom'].set_color(COLORS['grid'])
    ax.spines['top'].set_color(COLORS['grid'])
    ax.spines['left'].set_color(COLORS['grid'])
    ax.spines['right'].set_color(COLORS['grid'])
    
    ax.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    
    # Legend
    ax.legend(loc='upper right', framealpha=0.9, facecolor=COLORS['surface'],
              labelcolor=COLORS['text'])
    
    plt.tight_layout()
    
    # Kaydet
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches='tight',
                   facecolor=COLORS['background'], edgecolor='none')
    
    return fig


def plot_convergence(
    distance_history: List[float],
    iteration_best: Optional[List[float]] = None,
    title: str = "Yakinsama Grafigi",
    save_path: str = "figure/convergence.png",
    figsize: Tuple[int, int] = (12, 6)
) -> plt.Figure:
    """
    İterasyonlara göre en kısa mesafe grafiğini çizer.
    
    Args:
        distance_history: Global en iyi mesafe geçmişi
        iteration_best: Her iterasyonun en iyi mesafesi
        title: Grafik başlığı
        save_path: Kayıt yolu
        figsize: Grafik boyutu
        
    Returns:
        Matplotlib Figure nesnesi
    """
    fig, ax = plt.subplots(figsize=figsize, facecolor=COLORS['background'])
    ax.set_facecolor(COLORS['background'])
    
    iterations = range(1, len(distance_history) + 1)
    
    # Global en iyi mesafe
    ax.plot(
        iterations, distance_history,
        color=COLORS['primary'],
        linewidth=2.5,
        label='Global En Iyi Mesafe',
        marker='o',
        markersize=3,
        markevery=max(1, len(distance_history) // 20)
    )
    
    # İterasyon en iyileri
    if iteration_best:
        ax.plot(
            iterations, iteration_best,
            color=COLORS['accent'],
            linewidth=1.5,
            alpha=0.7,
            label='Iterasyon En Iyisi',
            linestyle='--'
        )
    
    # En iyi değeri vurgula
    min_distance = min(distance_history)
    min_iteration = distance_history.index(min_distance) + 1
    
    ax.scatter(
        [min_iteration], [min_distance],
        color=COLORS['danger'], s=150, zorder=5,
        marker='*', label=f'En Iyi: {min_distance:.2f} km'
    )
    
    ax.axhline(
        y=min_distance, color=COLORS['secondary'],
        linestyle=':', alpha=0.5, linewidth=1.5
    )
    
    # Grafik düzenlemeleri
    ax.set_xlabel('Iterasyon', fontsize=12, color=COLORS['text'])
    ax.set_ylabel('Mesafe (km)', fontsize=12, color=COLORS['text'])
    ax.set_title(title, fontsize=16, fontweight='bold', color=COLORS['text'], pad=20)
    
    ax.tick_params(colors=COLORS['text'])
    ax.spines['bottom'].set_color(COLORS['grid'])
    ax.spines['top'].set_color(COLORS['grid'])
    ax.spines['left'].set_color(COLORS['grid'])
    ax.spines['right'].set_color(COLORS['grid'])
    
    ax.grid(True, alpha=0.3, color=COLORS['grid'], linestyle='--')
    
    # Legend
    ax.legend(loc='upper right', framealpha=0.9, facecolor=COLORS['surface'],
              labelcolor=COLORS['text'])
    
    plt.tight_layout()
    
    # Kaydet
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches='tight',
                   facecolor=COLORS['background'], edgecolor='none')
    
    return fig


def plot_pheromone_heatmap(
    pheromone_matrix: np.ndarray,
    location_names: List[str],
    title: str = "Feromon Yogunlugu",
    save_path: str = "figure/pheromone.png",
    figsize: Tuple[int, int] = (12, 10)
) -> plt.Figure:
    """
    Feromon matrisini ısı haritası olarak çizer.
    
    Args:
        pheromone_matrix: Feromon matrisi
        location_names: Lokasyon isimleri
        title: Grafik başlığı
        save_path: Kayıt yolu
        figsize: Grafik boyutu
        
    Returns:
        Matplotlib Figure nesnesi
    """
    fig, ax = plt.subplots(figsize=figsize, facecolor=COLORS['background'])
    
    # Isı haritası
    im = ax.imshow(pheromone_matrix, cmap='YlOrRd', aspect='auto')
    
    # Renk çubuğu
    cbar = plt.colorbar(im, ax=ax)
    cbar.ax.yaxis.set_tick_params(color=COLORS['text'])
    cbar.ax.set_ylabel('Feromon Yogunlugu', color=COLORS['text'])
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=COLORS['text'])
    
    # Etiketler
    short_names = [n[:15] + "..." if len(n) > 15 else n for n in location_names]
    ax.set_xticks(range(len(location_names)))
    ax.set_yticks(range(len(location_names)))
    ax.set_xticklabels(short_names, rotation=45, ha='right', fontsize=8)
    ax.set_yticklabels(short_names, fontsize=8)
    
    ax.tick_params(colors=COLORS['text'])
    ax.set_title(title, fontsize=14, fontweight='bold', color=COLORS['text'], pad=15)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150, bbox_inches='tight',
                   facecolor=COLORS['background'], edgecolor='none')
    
    return fig


if __name__ == "__main__":
    # Test
    test_coords = [
        (39.9334, 32.8597),
        (39.9012, 32.8634),
        (39.9456, 32.8123),
        (39.8723, 32.7345),
        (39.9834, 32.8789),
    ]
    test_names = ["Merkez", "Okul 1", "Okul 2", "Okul 3", "Okul 4"]
    test_route = [0, 2, 4, 1, 3]
    test_history = [500, 480, 460, 450, 445, 440, 438, 435, 432, 430]
    
    print("Grafikler olusturuluyor...")
    plot_route(test_coords, test_route, test_names)
    plot_convergence(test_history)
    print("Tamamlandi!")
