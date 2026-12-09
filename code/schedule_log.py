<<<<<<< Updated upstream
=======
import os
import datetime

data_jadwal = []
file_log = "logs/log_penyiraman.csv"

durasi_maksimum = 60
daftar_hari = ["senin", "selasa", "rabu", "kamis", "jumat", "sabtu", "minggu"]
opsi_pemicu = ["OTOMATIS", "MANUAL", "TERJADWAL"]


# ===================== PENJADWALAN =====================

def validasi_jadwal(hari, jam, durasi):
    hari = hari.lower().strip()
    if hari != "harian" and hari not in daftar_hari:
        return False, "Hari tidak valid! Isi 'harian' atau nama hari (contoh: senin)."
    if len(jam) != 5 or jam[2] != ":" or not jam[:2].isdigit() or not jam[3:].isdigit():
        return False, "Format jam tidak valid! Gunakan HH:MM (contoh: 06:00)."
    if int(jam[:2]) > 23 or int(jam[3:]) > 59:
        return False, "Jam tidak valid! Jam 00-23 dan menit 00-59."
    if durasi < 1 or durasi > durasi_maksimum:
        return False, f"Durasi harus 1 - {durasi_maksimum} detik."
    return True, "Jadwal valid"


def tambah_jadwal(hari, jam, durasi):
    valid, pesan = validasi_jadwal(hari, jam, durasi)
    if not valid:
        print(pesan)
        return
    data_jadwal.append({"hari": hari.lower().strip(), "jam": jam, "durasi": durasi})
    print("Jadwal berhasil ditambahkan!")


def tampilkan_jadwal():
    print("\n=== Daftar Jadwal Penyiraman ===")
    if len(data_jadwal) == 0:
        print("Belum ada jadwal tersimpan.")
        return
    for i, jadwal in enumerate(data_jadwal):
        print(f"{i + 1}. {jadwal['hari'].capitalize()} | Pukul {jadwal['jam']} | Durasi {jadwal['durasi']} detik")


def hapus_jadwal():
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

def tulis_log(nama_tanaman, pemicu, durasi, kelembapan_awal, kelembapan_akhir, status="BERHASIL"):
    os.makedirs("logs", exist_ok=True)
    file_baru = not os.path.exists(file_log) or os.path.getsize(file_log) == 0
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(file_log, "a", encoding="utf-8") as file:
        if file_baru:
            file.write("Waktu,Tanaman,Pemicu,Durasi (detik),Kelembapan Awal (%),Kelembapan Akhir (%),Status\n")
        file.write(f"{waktu},{nama_tanaman},{pemicu},{durasi},{kelembapan_awal},{kelembapan_akhir},{status}\n")


def baca_log():
    daftar_log = []
    try:
        with open(file_log, "r", encoding="utf-8") as file:
            for baris in file:
                baris = baris.strip()
                if baris != "":
                    daftar_log.append(baris.split(","))
    except FileNotFoundError:
        pass
    return daftar_log


def tampilkan_log():
    print("\n=== Riwayat Aktivitas Penyiraman ===")
    daftar_log = baca_log()
    if len(daftar_log) <= 1:
        print("Belum ada riwayat penyiraman tercatat.")
        return

    for i, log in enumerate(daftar_log[1:], start=1):
        if len(log) >= 7:
            print(f"{i}. [{log[0]}] {log[1]} | {log[2]} | {log[3]} dtk | Tanah: {log[4]}% -> {log[5]}% | {log[6]}")
        elif len(log) >= 6:
            print(f"{i}. [{log[0]}] {log[1]} | {log[2]} dtk | Tanah: {log[3]}% -> {log[4]}% | {log[5]}")


def menu_schedule_log():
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
            tampilkan_log()
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid!")
>>>>>>> Stashed changes
