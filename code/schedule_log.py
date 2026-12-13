import os
import datetime

import auth_device

# ===================== KONFIGURASI & DATA =====================

data_jadwal = []
file_log = "logs/log_penyiraman.csv"

durasi_maksimum = 60
daftar_hari = ["senin", "selasa", "rabu", "kamis", "jumat", "sabtu", "minggu"]
opsi_pemicu = ["OTOMATIS", "MANUAL", "TERJADWAL"]


# ===================== PENJADWALAN =====================

def validasi_jadwal(hari, jam, durasi):
    """Cek hari, jam, dan durasi. Mengembalikan (True/False, pesan)."""
    hari = hari.lower().strip()

    # Validasi hari
    if hari != "harian" and hari not in daftar_hari:
        return False, "Hari tidak valid! Isi 'harian' atau nama hari (contoh: senin)."

    # Validasi format jam (HH:MM)
    if len(jam) != 5 or jam[2] != ":" or not jam[:2].isdigit() or not jam[3:].isdigit():
        return False, "Format jam tidak valid! Gunakan HH:MM (contoh: 06:00)."

    # Validasi rentang jam dan menit
    if int(jam[:2]) > 23 or int(jam[3:]) > 59:
        return False, "Jam tidak valid! Jam 00-23 dan menit 00-59."

    # Validasi durasi
    if durasi < 1 or durasi > durasi_maksimum:
        return False, f"Durasi harus 1 - {durasi_maksimum} detik."

    return True, "Jadwal valid"


def tambah_jadwal(hari, jam, durasi):
    """Tambahkan jadwal baru jika data valid."""
    valid, pesan = validasi_jadwal(hari, jam, durasi)
    if not valid:
        print(pesan)
        return

    data_jadwal.append({"hari": hari.lower().strip(), "jam": jam, "durasi": durasi})
    print("Jadwal berhasil ditambahkan!")


def tampilkan_jadwal():
    """Tampilkan semua jadwal yang tersimpan."""
    print("\n=== Daftar Jadwal Penyiraman ===")
    if len(data_jadwal) == 0:
        print("Belum ada jadwal tersimpan.")
        return

    for i, jadwal in enumerate(data_jadwal):
        print(
            f"{i + 1}. {jadwal['hari'].capitalize()} | "
            f"Pukul {jadwal['jam']} | "
            f"Durasi {jadwal['durasi']} detik"
        )


def hapus_jadwal():
    """Hapus jadwal berdasarkan nomor yang dipilih."""
    tampilkan_jadwal()
    if len(data_jadwal) == 0:
        return

    try:
        nomor = int(input("Masukkan nomor jadwal yang ingin dihapus : "))
        if 1 <= nomor <= len(data_jadwal):
            terhapus = data_jadwal.pop(nomor - 1)
            print(f"Jadwal {terhapus['hari']} pukul {terhapus['jam']} berhasil dihapus.")
        else:
            print("Nomor jadwal tidak ditemukan.")
    except ValueError:
        print("Input harus berupa angka!")


# ===================== RIWAYAT / LOGGING =====================

def tulis_log(user_aktif,nama_tanaman, pemicu, durasi, kelembapan_awal, kelembapan_akhir, status="BERHASIL"):
    """Catat satu aktivitas penyiraman ke file CSV."""
    os.makedirs("logs", exist_ok=True)
    file_baru = not os.path.exists(file_log) or os.path.getsize(file_log) == 0
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(file_log, "a", encoding="utf-8") as file:
        if file_baru:
            file.write(
                "Email,Waktu,Tanaman,Pemicu,Durasi (detik)," #menambahkan email
                "Kelembapan Awal (%),Kelembapan Akhir (%),Status\n"
            )
        file.write(
            f"{user_aktif},{waktu},{nama_tanaman},{pemicu},{durasi},"
            f"{kelembapan_awal},{kelembapan_akhir},{status}\n"
        )


def baca_log(user_aktif=None):
    """Baca isi file CSV log sebagai list of list."""
    daftar_log = []
    try:
        with open(file_log, "r", encoding="utf-8") as file:
            for i, baris in enumerate(file):
                baris = baris.strip()
                # if baris != "":
                    # daftar_log.append(baris.split(","))
                if baris == "" or i == 0:
                    continue

                kolom = baris.split(",")
                if user_aktif is None or kolom[0] == user_aktif:
                    daftar_log.append(kolom)

    except FileNotFoundError:
        pass
    return daftar_log


def tampilkan_log(user_aktif):
    """Tampilkan riwayat penyiraman dari file CSV log."""
    print("\n=== Riwayat Aktivitas Penyiraman ===")
    daftar_log = baca_log(user_aktif)
    if len(daftar_log) == 0: # tidak <= 0
        print("Belum ada riwayat penyiraman tercatat.")
        return

    # for i, log in enumerate(daftar_log[1:], start=1):
    for i, log in enumerate(daftar_log, start=1):
        # if len(log) >= 7:
        if len(log) >= 8:

            # DIGESER KE KANAN KARENA INDEX 0 JADI EMAIL

            print(
                f"{i}. [{log[1]}] {log[2]} | {log[3]} | {log[4]} dtk | "
                f"Tanah: {log[5]}% -> {log[6]}% | {log[7]}"
            )
        # elif len(log) >= 6:
        elif len(log) >= 7:
            print(
                f"{i}. [{log[1]}] {log[2]} | {log[3]} dtk | "
                f"Tanah: {log[4]}% -> {log[5]}% | {log[6]}"
            )


# ===================== MENU =====================

def menu_schedule_log():
    """Menu utama untuk mengelola jadwal dan melihat riwayat."""
    while True:
        print("\n=== Menu Schedule & Log ===")
        print("1. Tambah Jadwal Penyiraman")
        print("2. Lihat Daftar Jadwal")
        print("3. Hapus Jadwal")
        print("4. Lihat Riwayat Penyiraman (CSV Log)")
        print("0. Kembali ke Menu Utama")

        pilih = input("Pilih menu (1/2/3/4/0) : ").strip()

        if pilih == "1":
            hari = input("Masukkan hari ('harian' atau senin-minggu) : ")
            jam = input("Masukkan jam (HH:MM, contoh 06:00)        : ").strip()
            try:
                durasi = int(input(f"Masukkan durasi (1-{durasi_maksimum} detik)           : "))
                tambah_jadwal(hari, jam, durasi)
            except ValueError:
                print("Durasi harus berupa angka!")
        elif pilih == "2":
            tampilkan_jadwal()
        elif pilih == "3":
            hapus_jadwal()
        elif pilih == "4":
            tampilkan_log(auth_device.user_aktif)
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid!")