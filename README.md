# 🌿 project-APWS (Automatic Plant Watering System) - CLI Simulation

Program simulasi berbasis baris perintah (**Command Line Interface / CLI**) untuk sistem penyiraman tanaman otomatis (_Automatic Plant Watering System_). Program mensimulasikan pembacaan sensor kelembapan tanah, suhu dan kelembapan udara, serta level air tandon, lalu mengendalikan pompa dengan logika proteksi pengaman (_failsafe_).

Proyek ini dikembangkan mengacu pada dokumen **Spesifikasi Kebutuhan Perangkat Lunak (SKPL) APWS**.

---

## 📌 Fitur Utama

- **Autentikasi Akun:** Registrasi dan login dengan email + kata sandi (minimal 6 karakter). Kata sandi disimpan dalam bentuk hash SHA-256.
- **Multi-Profil Tanaman:** Setiap akun dapat memiliki lebih dari satu profil tanaman dengan ambang batas kelembapan sendiri (default **Tanaman Umum**: Min 40%, Maks 70%). Profil dapat ditambah, diubah, dihapus, dan dipilih sebagai profil aktif.
- **Sensor Monitor:** Menampilkan data simulasi kelembapan tanah, suhu, kelembapan udara, dan level air tandon, lengkap dengan validasi data dan notifikasi (tanah kering / air tandon menipis).
- **Penyiraman Otomatis:** Pompa menyala jika kelembapan tanah di bawah batas minimum profil aktif, dan berhenti saat batas maksimum tercapai atau durasi maksimum habis.
- **Penyiraman Manual ("Siram Sekarang"):** Pengguna menentukan durasi 1–60 detik.
- **Sistem Pengaman (Failsafe):**
  - Durasi penyiraman dibatasi maksimal **60 detik** untuk mencegah _over-watering_.
  - Pompa tidak dinyalakan jika level air tandon `KURANG` (_dry-run protection_). Percobaan ini tetap dicatat di log dengan status `GAGAL (AIR KURANG)`.
  - Penyiraman dapat dihentikan darurat kapan saja dengan **Ctrl+C**.
- **Riwayat (Logging):** Setiap penyiraman dicatat ke file CSV: waktu, tanaman, pemicu, durasi, kelembapan awal dan akhir, serta status.
- **Penjadwalan:** Menambah, melihat, dan menghapus jadwal penyiraman (harian / per hari, jam, durasi).

> ⚠️ **Catatan:** Jadwal saat ini hanya disimpan di memori selama program berjalan dan **belum menjalankan penyiraman secara otomatis**. Data sensor juga dihasilkan secara acak (simulasi), bukan dibaca dari Wokwi.

---

## 🛠️ Komponen & Parameter Sistem

| Parameter / Komponen                       | Peran dalam Simulasi                                       | Acuan SKPL |
| :----------------------------------------- | :--------------------------------------------------------- | :--------- |
| **Sensor Kelembapan Tanah**                | Mengukur persentase kadar air tanah (0–100%)               | SKPL-F-001 |
| **Sensor Suhu & Kelembapan Udara (DHT22)** | Mengukur suhu (10–50 °C) dan kelembapan udara (0–100%)     | SKPL-F-002 |
| **Sensor Level Air**                       | Mendeteksi ketersediaan air tandon (`CUKUP` / `KURANG`)    | SKPL-F-003 |
| **Relay & Pompa Air**                      | Mengendalikan status aliran air (Aktif / Nonaktif)         | SKPL-F-007 |
| **Ambang Batas (Threshold)**               | Nilai acuan aktivasi otomatis (default: Min 40%, Maks 70%) | SKPL-F-006 |

---

## 💻 Tech Stack

- **Bahasa Pemrograman:** Python 3.8+ (hanya library standar: `os`, `csv`, `json`, `hashlib`, `time`, `datetime`, `random`)
- **Antarmuka:** Command Line Interface (CLI / Terminal Interaktif)
- **Penyimpanan Data:** CSV (data akun & log penyiraman)
- **Simulasi Perangkat Keras:** Wokwi Simulator
- **Version Control:** Git & GitHub

---

## 🚀 Instalasi & Penggunaan

Tidak ada dependensi eksternal, jadi tidak perlu `pip install`.

```bash
git clone https://github.com/Fivnn1/project-APWS.git
cd project-APWS
python code/main.py
```

Jalankan dari folder utama repositori agar folder `data/` dan `logs/` dibuat di tempat yang benar (path file bersifat relatif terhadap lokasi menjalankan program).

### Alur Penggunaan

1. Registrasi akun baru, lalu login.
2. Menu utama:
   1. **Watering Control**: penyiraman otomatis atau manual
   2. **Sensor Monitor**: lihat data sensor simulasi
   3. **Schedule & Log**: kelola jadwal dan lihat riwayat penyiraman
   4. **Kelola Profil Tanaman**: atur multi-profil dan ambang batas
   0. **Logout / Keluar**

### File yang Dihasilkan

| File                      | Isi                                                                                                             |
| :------------------------ | :-------------------------------------------------------------------------------------------------------------- |
| `data/data_pengguna.csv`  | Akun (email, hash kata sandi) dan profil tanaman                                                                |

---

## 📂 Struktur Repositori

```text
project-APWS/
├── code/                    # Kode sumber simulasi
│   ├── main.py              # Entry-point: menu utama CLI & kontrol penyiraman
│   ├── auth_device.py       # Akun (registrasi/login) & pengaturan profil tanaman
│   ├── sensor_monitor.py    # Simulasi & validasi data sensor
│   └── schedule_log.py      # Penjadwalan & riwayat (logging)
├── data/                    # Dibuat otomatis saat registrasi pertama
│   └── data_pengguna.csv
├── logs/                    # Penyimpanan file log
│   └── .gitkeep
├── .gitignore
├── requirements.txt
└── README.md
```
