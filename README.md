# 🐜 Karınca Kolonisi Algoritması ile Yol Optimizasyonu

Ankara İl Milli Eğitim Müdürlüğü'nün 15 farklı ilçedeki okula müfredat kitaplarını ulaştırması için en kısa rotayı bulan bir ACO (Ant Colony Optimization) uygulaması.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 📋 İçindekiler

- [Proje Hakkında](#-proje-hakkında)
- [Özellikler](#-özellikler)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [ACO Algoritması](#-aco-algoritması)
- [Dosya Yapısı](#-dosya-yapısı)
- [Parametreler](#️-parametreler)
- [Ekran Görüntüleri](#-ekran-görüntüleri)

## 🎯 Proje Hakkında

Bu proje, Gezgin Satıcı Problemi'nin (TSP) bir varyasyonunu Karınca Kolonisi Optimizasyonu algoritması kullanarak çözer. Ankara'daki Milli Eğitim Müdürlüğü merkezinden başlayarak 15 farklı okula kitap dağıtımı için en verimli rotayı bulur.

### Problem Tanımı
- **Başlangıç Noktası:** Ankara İl Milli Eğitim Müdürlüğü
- **Hedef Noktalar:** 15 farklı ilçedeki okul
- **Amaç:** Tüm okulları ziyaret eden en kısa rotayı bulmak

## ✨ Özellikler

- 🗺️ **İnteraktif Harita:** Folium ile etkileşimli harita görünümü
- ⚙️ **Ayarlanabilir Parametreler:** α, β, buharlaşma oranı, karınca ve iterasyon sayısı
- 📊 **Görselleştirmeler:**
  - Optimum rota çizimi
  - Yakınsama grafiği
  - Feromon yoğunluk haritası
- 📍 **Google Maps Entegrasyonu:** Gerçek koordinat çekme desteği
- 💾 **Veri İndirme:** Rota verilerini CSV olarak kaydetme
- 🎨 **Modern UI:** Koyu tema, gradient renkler, animasyonlar

## 🚀 Kurulum

### Gereksinimler
- Python 3.9+
- pip (Python paket yöneticisi)

### Adımlar

1. **Projeyi klonlayın:**
```bash
git clone <repo-url>
cd yzs-map
```

2. **Sanal ortam oluşturun (önerilir):**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. **Bağımlılıkları yükleyin:**
```bash
pip install -r requirements.txt
```

4. **Ortam değişkenlerini ayarlayın (opsiyonel):**
```bash
cp .env.example .env
# .env dosyasını düzenleyerek Google Maps API anahtarınızı ekleyin
```

5. **Uygulamayı başlatın:**
```bash
streamlit run main.py
```

## 📖 Kullanım

1. Tarayıcınızda `http://localhost:8501` adresini açın
2. Sol panelden ACO parametrelerini ayarlayın:
   - **α (Alpha):** Feromon önemi
   - **β (Beta):** Mesafe önemi
   - **ρ (Rho):** Buharlaşma oranı
   - **Karınca Sayısı:** Her iterasyondaki karınca miktarı
   - **İterasyon Sayısı:** Algoritmanın tekrar sayısı
3. "Algoritmayı Başlat" butonuna tıklayın
4. Sonuçları inceleyin:
   - Harita üzerinde optimum rota
   - Yakınsama grafiği
   - Rota detayları tablosu

## 🐜 ACO Algoritması

### Nasıl Çalışır?

Karınca Kolonisi Optimizasyonu, gerçek karıncaların yiyecek arama davranışından esinlenmiştir:

1. **Başlangıç:** Karıncalar rastgele yollar seçer
2. **Feromon Bırakma:** Kısa yollar daha fazla feromon alır
3. **Olasılıksal Seçim:** Sonraki şehir seçimi feromon ve mesafeye göre yapılır
4. **Buharlaşma:** Her iterasyonda feromonlar azalır
5. **Yakınsama:** Zamanla en iyi rota belirlenir

### Matematiksel Formül

Şehir seçim olasılığı:

```
         τ[i,j]^α × η[i,j]^β
P[i,j] = ─────────────────────
         Σ τ[i,k]^α × η[i,k]^β
```

Burada:
- `τ[i,j]` = i'den j'ye feromon miktarı
- `η[i,j]` = 1/mesafe (görünürlük)
- `α` = Feromon önemi
- `β` = Mesafe önemi

## 📁 Dosya Yapısı

```
yzs-map/
├── main.py              # Streamlit ana uygulama
├── config.py            # ACO parametre ayarları
├── coordinates.py       # Lokasyon verileri
├── plotting.py          # Görselleştirme fonksiyonları
├── requirements.txt     # Python bağımlılıkları
├── .env                 # Ortam değişkenleri (API key)
├── .env.example         # Örnek ortam değişkenleri
├── README.md            # Bu dosya
│
├── core/                # Algoritma modülleri
│   ├── __init__.py
│   ├── haversine.py     # Mesafe hesaplama
│   ├── matrix_utils.py  # Matris yardımcıları
│   └── ant_algorithm.py # ACO algoritması
│
└── figure/              # Oluşturulan grafikler
    ├── rota.png
    ├── convergence.png
    └── pheromone.png
```

## ⚙️ Parametreler

| Parametre | Varsayılan | Aralık | Açıklama |
|-----------|------------|--------|----------|
| α (Alpha) | 1.0 | 0.1 - 5.0 | Feromon izlerinin karar vermede ağırlığı |
| β (Beta) | 2.0 | 0.1 - 10.0 | Mesafe bilgisinin karar vermede ağırlığı |
| ρ (Rho) | 0.5 | 0.1 - 0.9 | Feromon buharlaşma oranı |
| Karınca Sayısı | 20 | 5 - 100 | Her iterasyondaki karınca miktarı |
| İterasyon | 100 | 10 - 500 | Algoritma tekrar sayısı |

### Parametre Önerileri

- **Hızlı sonuç için:** Düşük karınca sayısı (10-15), düşük iterasyon (50)
- **En iyi sonuç için:** Yüksek karınca sayısı (30-50), yüksek iterasyon (200+)
- **Keşif odaklı:** Düşük α, yüksek β
- **Sömürü odaklı:** Yüksek α, düşük β

## 🖼️ Ekran Görüntüleri

### Ana Arayüz
- Modern koyu tema tasarımı
- Sol panelde ayarlanabilir parametreler
- Harita ve lokasyon listesi görünümü

### Sonuç Ekranı
- Optimum rota haritası
- Yakınsama grafiği
- Rota detay tablosu
- CSV indirme seçeneği

## 🤝 Katkıda Bulunma

1. Bu repoyu fork edin
2. Feature branch oluşturun (`git checkout -b feature/yeni-ozellik`)
3. Değişikliklerinizi commit edin (`git commit -am 'Yeni özellik eklendi'`)
4. Branch'i push edin (`git push origin feature/yeni-ozellik`)
5. Pull Request açın

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 📞 İletişim

Sorularınız için issue açabilirsiniz.

---

**🐜 Karıncalarla daha kısa yollar!**
