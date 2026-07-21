# TRX-CORE: AI Auto-Trader Platform (Phase 10)

TRX-CORE adalah platform *algorithmic trading* dan AI *quantitative analysis* kelas enterprise yang dirancang untuk beroperasi secara mandiri 24/7 di server lokal maupun lingkungan produksi awan. Sistem ini dibangun menggunakan arsitektur modular yang ketat (*Clean Architecture*), memproses data nyata langsung dari API bursa (*exchange*) resmi tanpa simulasi atau data tiruan.

---

## 🚀 Fitur Utama Sistem

### 1. Multi-Exchange & Account Management
* **Multi-Account**: Dukungan untuk beberapa API keys dan akun bursa yang berbeda secara simultan.
* **Smart Order Routing (SOR)**: Merutekan order secara cerdas berdasarkan likuiditas, spread, biaya (*fee*), dan latensi terkecil.
* **Arbitrage Detector**: Deteksi peluang arbitrase antar-bursa (*cross-exchange*) dan arbitrase segitiga secara real-time.

### 2. Multi-AI Consensus Engine
* **Ensemble AI Voting**: Menggabungkan berbagai model analisis (Machine Learning, Statistical, Rule-Based, Technical Indicator, dan Volume Profile).
* **Consensus Score**: Menghitung tingkat persetujuan (*agreement level*) dan tingkat ketidaksetujuan (*disagreement level*) dari seluruh model sebelum mengeksekusi order.
* **Explainable AI (XAI)**: Menyimpan justifikasi keputusan AI, kepentingan fitur (*feature importance*), dan regime pasar saat ini ke database untuk keperluan audit.

### 3. Backtesting & Walk-Forward Optimizer
* **Backtest Engine Profesional**: Mendukung pengujian multi-aset, multi-simbol, dan multi-kerangka waktu (*timeframe*) secara simultan.
* **Walk-Forward Analysis (WFA)**: Optimasi bergulir (*rolling optimization*) dengan pembagian jendela data latih (*training window*) dan data uji (*out-of-sample testing*).
* **Monte Carlo Simulation**: Menghitung probabilitas kebangkrutan (*probability of ruin*), *worst drawdown*, serta interval kepercayaan (*confidence interval*) hasil trading.

### 4. MLOps, Governance & Feature Store
* **Model Registry**: Pelacakan versi model, metadata, checksum integritas, dan parameter pelatihan secara transparan.
* **Feature Store**: Repositori terpusat untuk menyimpan indikator teknikal (EMA, RSI, MACD, ATR, Bollinger, dll.) dengan timestamp presisi.
* **Drift & Regime Detector**: Deteksi dini pergeseran performa model (*concept/data drift*) dan adaptasi otomatis terhadap regime pasar (Trending Bullish, Sideways, High/Low Volatility).

### 5. SRE, High Availability & Self-Healing
* **Service Watchdog**: Memantau liveness/readiness setiap modul dan melakukan restart otomatis (*graceful recovery*) jika terjadi kegagalan.
* **Local Failover**: Re-koneksi otomatis untuk Redis, PostgreSQL, dan koneksi WebSocket bursa tanpa menghentikan trading state.
* **Disaster Recovery**: Backup otomatis terenkripsi dan berkala untuk database, model AI, strategi, serta pengaturan sistem.

---

## 📂 Struktur Folder Proyek

```text
├── /backend                    # Server Utama (Python FastAPI)
│   ├── /api                    # Endpoint REST API (v1)
│   ├── /core                   # Keamanan (JWT, AES-256), Logger, dan Konfigurasi
│   ├── /database               # Koneksi PostgreSQL & Redis, Migrasi Alembic
│   ├── /models                 # Skema Database (Historical, Backtest, Portfolio, MLOps, Operations)
│   ├── /services               # Logika Bisnis Utama (Analysis, Execution, Risk Engine)
│   ├── /mlops                  # Feature Store, Model Registry, dan Drift Detector
│   ├── /portfolio_manager      # Manajemen Portfolio & Alokasi Modal
│   ├── /operations             # SRE Watchdog, Backup/Restore, dan Health Check
│   └── main.py                 # Titik Masuk (Entry Point) API Backend
├── /src                        # Dashboard Frontend (React + Vite + Tailwind CSS)
│   ├── /components             # Komponen UI Reusable & Grafik Recharts
│   ├── App.tsx                 # Aplikasi Utama & Manajemen State
│   └── main.tsx                # Entry Point Frontend
├── /nginx                      # Konfigurasi Reverse Proxy & TLS (Nginx)
├── docker-compose.yml          # Konfigurasi Orkestrasi Container Produksi
└── README.md                   # Panduan Instalasi dan Penggunaan
```

---

## 🛠️ Persyaratan Sistem (*Prerequisites*)

Sebelum menginstal, pastikan lingkungan Anda sudah terpasang:
* **Docker** (v20.10 atau lebih baru)
* **Docker Compose** (v2.0 atau lebih baru)
* **Python** (v3.10 atau lebih baru - jika ingin menjalankan secara lokal tanpa Docker)
* **Node.js** (v18 atau lebih baru - jika ingin melakukan pengembangan frontend secara lokal)

---

## ⚙️ Panduan Instalasi & Konfigurasi

### Langkah 1: Kloning Repositori
Kloning proyek ini ke server lokal atau VPS Anda:
```bash
git clone <repository-url>
cd <repository-directory>
```

### Langkah 2: Konfigurasi Environment Variables
Salin file `.env.example` ke `.env` di direktori utama:
```bash
cp .env.example .env
```
Buka file `.env` dan sesuaikan parameter berikut:
```env
# Server Configuration
SECRET_KEY="ganti-dengan-hash-rahasia-aes-256-anda"
GEMINI_API_KEY="api-key-gemini-anda"
APP_URL="http://localhost:3000"

# Database Configuration
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin123
POSTGRES_DB=trading_db
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis Cache
REDIS_HOST=redis
REDIS_PORT=6379

# Exchange Credentials (Binance, dll.)
BINANCE_API_KEY="api-key-binance-anda"
BINANCE_API_SECRET="secret-key-binance-anda"
```

### Langkah 3: Build & Jalankan Menggunakan Docker Compose
Jalankan seluruh layanan (Backend, Frontend, Postgres, Redis, Nginx) di latar belakang:
```bash
docker-compose up --build -d
```
Gunakan perintah ini untuk memantau status kontainer:
```bash
docker-compose ps
```

### Langkah 4: Inisialisasi Database (Migrasi Schema)
Lakukan migrasi database untuk membuat tabel-tabel utama yang diperlukan oleh engine:
```bash
docker-compose exec backend alembic upgrade head
```

---

## 📈 Panduan Penggunaan & Operasional

### 1. Mengakses Dashboard Enterprise
Setelah kontainer aktif, buka peramban (*browser*) Anda dan akses:
* **Dashboard Utama**: [http://localhost:3000](http://localhost:3000)
* **API Documentation (Swagger)**: [http://localhost:3000/docs](http://localhost:3000/docs) (Disediakan oleh Nginx proxy ke backend FastAPI port `8000`)

### 2. Memantau Aliran Data Realtime
Sistem akan langsung membuka koneksi WebSocket ke API bursa yang terkonfigurasi (default: `Binance WebSocket` untuk instrumen `BTC/USDT`). Grafik candlestick, volume, serta kedalaman pasar (*order book depth*) akan diperbarui secara real-time di dashboard tanpa perlu memuat ulang peramban.

### 3. Mengatur Parameter Manajemen Risiko (*Risk Parameters*)
Sistem secara ketat menerapkan parameter risiko di setiap transaksi. Anda dapat memantau parameter berikut dari halaman **Risk Settings Manager** pada dashboard:
* **Position Size Risk**: Persentase modal maksimum per transaksi.
* **Max Daily Loss & Max Drawdown**: Batas kerugian harian untuk penghentian otomatis (*circuit breaker*).
* **Max Position Value**: Eksposur maksimum untuk satu posisi aset.

### 4. Pelacakan Model AI & Drift Detection
Pada modul MLOps, Anda dapat memantau kesehatan model AI yang sedang berjalan secara real-time. Jika tingkat akurasi prediksi (*prediction accuracy*) atau rasio profit (*profit factor*) turun di bawah ambang batas yang dikonfigurasi, sistem akan secara otomatis memicu proses **Retraining Engine** untuk melatih ulang model menggunakan data pasar terbaru di Feature Store.

---

## 🛡️ SRE & Pemeliharaan Mandiri (*Self-Healing*)

### 1. Rotasi Log Otomatis (*Log Rotation*)
Log sistem (Trading, AI, Security, API) disimpan secara terstruktur di bawah `/var/log/trading/` dan dirotasi secara otomatis setiap hari untuk mencegah kepenuhan ruang penyimpanan disk.

### 2. Backup & Restore Database Berkala
Backup PostgreSQL dijadwalkan secara otomatis setiap hari menggunakan job scheduler internal:
* **Lokasi Backup**: Di dalam volume kontainer `/backend/backups/`
* **Trigger Manual**:
  ```bash
  docker-compose exec backend python -c "from operations.backup.service import run_backup; run_backup()"
  ```

### 3. Verifikasi Kesehatan Liveness & Readiness
Layanan monitoring (seperti Prometheus/Grafana) dapat memanfaatkan endpoint berikut untuk memantau kesehatan kontainer backend:
* **Liveness**: `GET /api/v1/health`
* **Readiness**: `GET /api/v1/readiness`
* **Prometheus Metrics**: `GET /api/v1/metrics`

---

## 🔧 Penyelesaian Masalah (*Troubleshooting*)

* **Masalah: Koneksi Refused ke API Backend**
  * *Solusi*: Pastikan kontainer backend berjalan dengan baik menggunakan `docker-compose logs backend`. Periksa apakah port `8000` mengalami konflik dengan aplikasi lain di server Anda.

* **Masalah: Tabel Database Tidak Ditemukan**
  * *Solusi*: Jalankan migrasi database ulang menggunakan perintah `docker-compose exec backend alembic upgrade head` untuk memastikan seluruh tabel (termasuk modul baru Phase 10) berhasil diinisialisasi.

* **Masalah: WebSocket Exchange Putus**
  * *Solusi*: Engine dilengkapi dengan modul watchdog yang akan mendeteksi putusnya koneksi dalam waktu kurang dari 5 detik dan secara otomatis melakukan jabat tangan ulang (*handshake*) ke bursa.

---

*Dikembangkan dengan standar industri kuantitatif tinggi untuk menjamin keamanan, keandalan, dan latensi rendah pada transaksi otomatis.*
