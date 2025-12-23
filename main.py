"""
Karınca Kolonisi Algoritması ile Yol Optimizasyonu
Streamlit Ana Uygulama

Bu uygulama, Ankara ilindeki Milli Eğitim Müdürlüğü'nden
15 okula en kısa rotayı bulan bir ACO algoritması sunar.
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import numpy as np
import time
import os

from config import (
    DEFAULT_ALPHA, DEFAULT_BETA, DEFAULT_EVAPORATION_RATE,
    DEFAULT_ANT_COUNT, DEFAULT_ITERATIONS,
    MIN_ALPHA, MAX_ALPHA, MIN_BETA, MAX_BETA,
    MIN_EVAPORATION, MAX_EVAPORATION, MIN_ANTS, MAX_ANTS,
    MIN_ITERATIONS, MAX_ITERATIONS,
    MAP_CENTER, MAP_ZOOM
)
from coordinates import (
    LOCATIONS, get_coordinates_array, get_location_names,
    update_coordinates_from_api, initialize_coordinates
)
from core import run_aco, create_distance_matrix, get_matrix_statistics
from plotting import plot_route, plot_convergence, plot_pheromone_heatmap

# Sayfa yapılandırması
st.set_page_config(
    page_title="ACO Rota Optimizasyonu",
    page_icon="🐜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Light Theme
st.markdown("""
<style>
    /* Ana tema - Light */
    .stApp {
        background: #f8fafc;
    }
    
    /* Başlık stilleri */
    .main-header {
        color: #1e293b;
        font-size: 2.5rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .sub-header {
        color: #000000;
        text-align: center;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    /* Kart stilleri */
    .stat-card {
        background: #ffffff;
        border-radius: 8px;
        padding: 1.5rem;
        border: 1px solid #e2e8f0;
        margin-bottom: 1rem;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: 700;
        color: #2563eb;
    }
    
    .stat-label {
        color: #64748b;
        font-size: 0.9rem;
        margin-top: 0.5rem;
    }
    
    /* Algoritma sonuç kartı */
    .result-card {
        background: #ecfdf5;
        border-radius: 8px;
        padding: 2rem;
        border: 1px solid #10b981;
        margin: 1rem 0;
    }
    
    /* Sidebar stilleri */
    .css-1d391kg {
        background: #f8fafc;
    }
    
    /* Button stilleri */
    .stButton > button {
        background: #2563eb;
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        width: 100%;
    }
    
    .stButton > button:hover {
        background: #1d4ed8;
    }
    
    /* Metrik stilleri */
    .metric-container {
        display: flex;
        gap: 1rem;
        flex-wrap: wrap;
    }
    
    /* Lokasyon listesi */
    .location-item {
        background: #ffffff;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #2563eb;
        color: #1e293b;
    }
    
    .location-item.headquarters {
        border-left-color: #ef4444;
        background: #fef2f2;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: #2563eb;
    }
    
    /* Divider */
    .divider {
        height: 1px;
        background: #e2e8f0;
        margin: 2rem 0;
    }
    
    /* Info box */
    .info-box {
        background: #eff6ff;
        border-radius: 8px;
        padding: 1rem;
        border: 1px solid #3b82f6;
        margin: 1rem 0;
    }
    
    /* Markdown başlık stilleri - siyah renk */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, 
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: #000000 !important;
    }
    
    /* Genel metin stilleri - siyah renk */
    .stMarkdown, .stMarkdown p, .stText, .stAlert p,
    .stSuccess, .stInfo, .stWarning, .stError {
        color: #000000 !important;
    }
    
    /* Success ve diğer alert mesajları */
    .stAlert > div {
        color: #000000 !important;
    }
    
    /* Status text ve dinamik metinler */
    .stEmpty, .element-container {
        color: #000000 !important;
    }
    
    /* Tab stilleri */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: #f1f5f9;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        color: #475569;
    }
    
    .stTabs [aria-selected="true"] {
        background: #2563eb;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


def create_map(locations: dict, route: list = None) -> folium.Map:
    """
    Folium haritası oluşturur.
    
    Args:
        locations: Lokasyon verileri
        route: Optimum rota (varsa)
        
    Returns:
        Folium Map nesnesi
    """
    m = folium.Map(
        location=MAP_CENTER,
        zoom_start=MAP_ZOOM,
        tiles='CartoDB positron'
    )
    
    location_list = list(locations.items())
    
    # Lokasyonları ekle
    for i, (name, info) in enumerate(location_list):
        # Koordinatlar None ise bu lokasyonu atla
        if info["lat"] is None or info["lng"] is None:
            continue
            
        is_hq = info["type"] == "headquarters"
        
        # Marker rengi ve ikonu
        if is_hq:
            icon = folium.Icon(color='red', icon='building', prefix='fa')
        else:
            icon = folium.Icon(color='blue', icon='school', prefix='fa')
        
        # Popup içeriği
        lat_str = f"{info['lat']:.4f}" if info['lat'] is not None else "N/A"
        lng_str = f"{info['lng']:.4f}" if info['lng'] is not None else "N/A"
        popup_html = f"""
        <div style="font-family: Arial; padding: 10px;">
            <h4 style="margin: 0; color: {'#ef4444' if is_hq else '#2563eb'};">{name}</h4>
            <p style="margin: 5px 0; color: #666;">
                📍 {lat_str}, {lng_str}
            </p>
        </div>
        """
        
        folium.Marker(
            location=[info["lat"], info["lng"]],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=name,
            icon=icon
        ).add_to(m)
    
    # Rotayı çiz
    if route:
        route_coords = []
        for idx in route:
            name = list(locations.keys())[idx]
            info = locations[name]
            route_coords.append([info["lat"], info["lng"]])
        
        # Başlangıç noktasına dönüş
        route_coords.append(route_coords[0])
        
        # Rota çizgisi
        folium.PolyLine(
            locations=route_coords,
            color='#10b981',
            weight=4,
            opacity=0.8,
            dash_array='10',
            tooltip='Optimum Rota'
        ).add_to(m)
        
        # Rota üzerinde oklar
        for i in range(len(route_coords) - 1):
            mid_lat = (route_coords[i][0] + route_coords[i+1][0]) / 2
            mid_lng = (route_coords[i][1] + route_coords[i+1][1]) / 2
            
            folium.CircleMarker(
                location=[mid_lat, mid_lng],
                radius=5,
                color='#10b981',
                fill=True,
                fillColor='#10b981',
                fillOpacity=1,
                tooltip=f"Adım {i+1}"
            ).add_to(m)
    
    return m


def main():
    """Ana uygulama fonksiyonu"""
    
    # Header
    st.markdown('<h1 class="main-header">Karınca Kolonisi Optimizasyonu</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Ankara İl Milli Eğitim Müdürlüğü - En Kısa Rota Bulucu</p>', unsafe_allow_html=True)
    
    # Session state başlat
    if 'result' not in st.session_state:
        st.session_state.result = None
    if 'running' not in st.session_state:
        st.session_state.running = False
    if 'coordinates_loaded' not in st.session_state:
        st.session_state.coordinates_loaded = False
    
    # Koordinatları API'den yükle (sadece bir kez)
    if not st.session_state.coordinates_loaded:
        with st.spinner("Koordinatlar Google Maps API'den çekiliyor..."):
            success = initialize_coordinates()
            if success:
                st.session_state.coordinates_loaded = True
                st.success("Tüm koordinatlar başarıyla yüklendi!")
            else:
                st.error("Koordinatlar yüklenemedi! Lütfen API anahtarınızı kontrol edin.")
                st.stop()

    
    # Sidebar - Parametreler
    with st.sidebar:
        st.markdown("## ACO Parametreleri")
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        # Alpha
        alpha = st.slider(
            "**α (Alpha)** - Feromon Önemi",
            min_value=MIN_ALPHA,
            max_value=MAX_ALPHA,
            value=DEFAULT_ALPHA,
            step=0.1,
            help="Feromon izlerinin karar vermede ne kadar önemli olduğunu belirler"
        )
        
        # Beta
        beta = st.slider(
            "**β (Beta)** - Mesafe Önemi",
            min_value=MIN_BETA,
            max_value=MAX_BETA,
            value=DEFAULT_BETA,
            step=0.1,
            help="Mesafe bilgisinin (heuristik) karar vermede ne kadar önemli olduğunu belirler"
        )
        
        # Evaporation
        evaporation = st.slider(
            "**ρ (Rho)** - Buharlaşma Oranı",
            min_value=MIN_EVAPORATION,
            max_value=MAX_EVAPORATION,
            value=DEFAULT_EVAPORATION_RATE,
            step=0.05,
            help="Her iterasyonda feromonların ne kadar buharlaşacağını belirler"
        )
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        # Ant count
        ant_count = st.slider(
            "Karınca Sayısı",
            min_value=MIN_ANTS,
            max_value=MAX_ANTS,
            value=DEFAULT_ANT_COUNT,
            step=5,
            help="Her iterasyonda çalışan karınca sayısı"
        )
        
        # Iterations
        iterations = st.slider(
            "İterasyon Sayısı",
            min_value=MIN_ITERATIONS,
            max_value=MAX_ITERATIONS,
            value=DEFAULT_ITERATIONS,
            step=10,
            help="Algoritmanın kaç kez tekrarlanacağı"
        )
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        # Başlat butonu
        start_button = st.button(
            "Algoritmayı Başlat",
            disabled=st.session_state.running,
            use_container_width=True
        )
        
        # Parametre özeti
        with st.expander("Parametre Özeti"):
            st.markdown(f"""
            | Parametre | Değer |
            |-----------|-------|
            | Alpha (α) | {alpha} |
            | Beta (β) | {beta} |
            | Buharlaşma (ρ) | {evaporation} |
            | Karınca Sayısı | {ant_count} |
            | İterasyon | {iterations} |
            """)
    
    # Ana içerik
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("### Harita")
        
        # Haritayı göster
        route = st.session_state.result.best_route if st.session_state.result else None
        m = create_map(LOCATIONS, route)
        st_folium(m, width=None, height=500)
    
    with col2:
        st.markdown("### Lokasyonlar")
        
        # Lokasyon tablosu
        location_data = []
        for name, info in LOCATIONS.items():
            is_hq = info["type"] == "headquarters"
            icon = "[M]" if is_hq else "[O]"
            lat_str = f"{info['lat']:.4f}" if info['lat'] is not None else "N/A"
            lng_str = f"{info['lng']:.4f}" if info['lng'] is not None else "N/A"
            location_data.append({
                "": icon,
                "Lokasyon": name,
                "Koord.": f"{lat_str}, {lng_str}"
            })
        
        location_df = pd.DataFrame(location_data)
        st.dataframe(
            location_df,
            use_container_width=True,
            hide_index=True,
            height=300
        )
        
        # İstatistikler
        st.markdown("### Mesafe İstatistikleri")
        coordinates = get_coordinates_array()
        dist_matrix = create_distance_matrix(coordinates)
        stats = get_matrix_statistics(dist_matrix)
        
        stat_col1, stat_col2 = st.columns(2)
        with stat_col1:
            st.metric("Min Mesafe", f"{stats['min']:.1f} km")
            st.metric("Ortalama", f"{stats['mean']:.1f} km")
        with stat_col2:
            st.metric("Max Mesafe", f"{stats['max']:.1f} km")
            st.metric("Std Sapma", f"{stats['std']:.1f} km")
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # Algoritma çalıştırma
    if start_button:
        st.session_state.running = True
        
        st.markdown("### Algoritma Çalışıyor...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        current_best = st.empty()
        
        coordinates = get_coordinates_array()
        location_names = get_location_names()
        
        # Callback fonksiyonu
        def update_progress(iteration, best_distance, best_route):
            progress = (iteration + 1) / iterations
            progress_bar.progress(progress)
            status_text.text(f"İterasyon: {iteration + 1}/{iterations}")
            current_best.markdown(f"**Şu anki en iyi mesafe:** {best_distance:.2f} km")
        
        # ACO çalıştır
        start_time = time.time()
        result = run_aco(
            coordinates=coordinates,
            alpha=alpha,
            beta=beta,
            evaporation_rate=evaporation,
            ant_count=ant_count,
            iterations=iterations,
            start_index=0,
            callback=update_progress
        )
        elapsed_time = time.time() - start_time
        
        st.session_state.result = result
        st.session_state.running = False
        
        progress_bar.progress(1.0)
        status_text.text("Algoritma tamamlandı!")
        
        st.success(f"Optimizasyon tamamlandı! Süre: {elapsed_time:.2f} saniye")
    
    # Sonuçlar
    if st.session_state.result:
        result = st.session_state.result
        location_names = get_location_names()
        coordinates = get_coordinates_array()
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown("## Optimizasyon Sonuçları")
        
        # Sonuç kartları
        result_col1, result_col2, result_col3 = st.columns(3)
        
        with result_col1:
            st.markdown("""
            <div class="stat-card">
                <div class="stat-value">{:.2f} km</div>
                <div class="stat-label">En Kısa Toplam Mesafe</div>
            </div>
            """.format(result.best_distance), unsafe_allow_html=True)
        
        with result_col2:
            improvement = ((result.distance_history[0] - result.best_distance) / result.distance_history[0]) * 100
            st.markdown("""
            <div class="stat-card">
                <div class="stat-value">{:.1f}%</div>
                <div class="stat-label">İyileşme Oranı</div>
            </div>
            """.format(improvement), unsafe_allow_html=True)
        
        with result_col3:
            st.markdown("""
            <div class="stat-card">
                <div class="stat-value">{} Durak</div>
                <div class="stat-label">Toplam Ziyaret Noktası</div>
            </div>
            """.format(len(result.best_route)), unsafe_allow_html=True)
        
        # Grafikler
        st.markdown("### Görselleştirmeler")
        
        tab1, tab2, tab3 = st.tabs(["Rota Grafiği", "Yakınsama Grafiği", "Feromon Haritası"])
        
        with tab1:
            fig_route = plot_route(
                coordinates,
                result.best_route,
                location_names,
                title="Optimum Dağıtım Rotası",
                save_path="figure/rota.png"
            )
            st.pyplot(fig_route)
        
        with tab2:
            fig_conv = plot_convergence(
                result.distance_history,
                result.iteration_best_distances,
                title="Yakınsama Grafiği - İterasyona Göre Mesafe",
                save_path="figure/convergence.png"
            )
            st.pyplot(fig_conv)
        
        with tab3:
            fig_pher = plot_pheromone_heatmap(
                result.pheromone_matrix,
                location_names,
                title="Feromon Yoğunluğu Haritası",
                save_path="figure/pheromone.png"
            )
            st.pyplot(fig_pher)
        
        # Rota detayları
        st.markdown("### Rota Detayları")
        
        route_data = []
        total_distance = 0
        
        for i, idx in enumerate(result.best_route):
            next_idx = result.best_route[(i + 1) % len(result.best_route)]
            dist_matrix = create_distance_matrix(coordinates)
            distance = dist_matrix[idx][next_idx]
            total_distance += distance
            
            route_data.append({
                "Sıra": i + 1,
                "Lokasyon": location_names[idx],
                "Sonraki Durak": location_names[next_idx],
                "Mesafe (km)": f"{distance:.2f}",
                "Kümülatif (km)": f"{total_distance:.2f}"
            })
        
        df = pd.DataFrame(route_data)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        # İndirme butonu
        st.download_button(
            label="Rota Verilerini İndir (CSV)",
            data=df.to_csv(index=False).encode('utf-8'),
            file_name="optimum_rota.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #475569; padding: 2rem;">
        <p>Karınca Kolonisi Optimizasyonu - Ankara Milli Eğitim Müdürlüğü Rota Bulucu</p>
        <p style="font-size: 0.8rem;">ACO ile en kısa mesafeyi bularak verimli dağıtım rotası oluşturma</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
