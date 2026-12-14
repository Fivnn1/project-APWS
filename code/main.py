import time
import datetime
import auth_device
from sensor_monitor import simulasi_data, validasi_data_sensor
from schedule_log import menu_schedule_log, tulis_log, durasi_maksimum


def jalankan_pompa(nama_tanaman, pemicu, tanah_awal, air, target_tanah=None, durasi_target=None):
    # Proteksi Dry-Run (mencegah pompa menyala saat air tandon kurang)
    if air == "KURANG":
        print(f"\n[PERINGATAN FAILSAFE - {nama_tanaman}] Air tandon berstatus KURANG!")
        print("Pompa dibatalkan untuk mencegah kerusakan pompa (Dry-Run Protection).")
        tulis_log(auth_device.user_aktif, nama_tanaman, pemicu, 0, tanah_awal, tanah_awal, status="GAGAL (AIR KURANG)")
        return

    tanah_sekarang = tanah_awal
    detik_berjalan = 0
    batas_waktu = durasi_target if durasi_target is not None else durasi_maksimum

    print(f"\n[POMPA AKTIF - {nama_tanaman} | {pemicu}] Menyiram... (Tekan Ctrl+C untuk berhenti darurat)")
    try:
        while detik_berjalan < batas_waktu:
            if target_tanah is not None and tanah_sekarang >= target_tanah:
                print(f"Target kelembapan maksimum ({target_tanah}%) telah tercapai!")
                break

            time.sleep(0.3)
            detik_berjalan += 1
            tanah_sekarang = min(100, tanah_sekarang + 3)
            print(f"  Detik ke-{detik_berjalan:02d} | Kelembapan tanah: {tanah_sekarang}%")

    except KeyboardInterrupt:
        print("\n[STOP MANUAL] Penyiraman dihentikan oleh pengguna!")

    print(f"[POMPA NONAKTIF] Selesai dalam {detik_berjalan} detik. Kelembapan akhir: {tanah_sekarang}%.")
    tulis_log(auth_device.user_aktif, nama_tanaman, pemicu, detik_berjalan, tanah_awal, tanah_sekarang, status="BERHASIL")


def menu_watering_control():
    while True:
        daftar_aktif = auth_device.get_profil_aktif()
        print(f"\n=== Menu Watering Control (Aktif: {len(daftar_aktif)}) ===")
        for i, p in enumerate(daftar_aktif, start=1):
            print(f"  {i}. {p['nama_tanaman']} (Target: {p['batas_min']}% - {p['batas_maks']}%)")
        print("1. Penyiraman Otomatis (Cek Sensor & Ambang Batas)")
        print("2. Penyiraman Manual (Siram Sekarang)")
        print("0. Kembali ke Menu Utama")

        pilih = input("Pilih mode penyiraman (1/2/0) : ").strip()

        if pilih == "1":
            for p in daftar_aktif:
                nama, b_min, b_maks = p["nama_tanaman"], p["batas_min"], p["batas_maks"]
                t, s, u, a = simulasi_data()
                print(f"\n[{nama}] Sensor -> Tanah: {t}%, Suhu: {s}°C, Udara: {u}%, Air Tandon: {a}")
                if t >= b_min:
                    print(f"Kelembapan tanah ({t}%) masih cukup (>= {b_min}%). Pompa tetap MATI.")
                else:
                    print(f"Kelembapan tanah ({t}%) di bawah batas minimum ({b_min}%). Memulai penyiraman otomatis...")
                    jalankan_pompa(nama, "OTOMATIS", t, a, target_tanah=b_maks)

        elif pilih == "2":
            target = daftar_aktif
            try:
                if len(daftar_aktif) > 1:
                    no = int(input("Pilih nomor profil (0 untuk semua profil aktif) : "))
                    if 1 <= no <= len(daftar_aktif):
                        target = [daftar_aktif[no - 1]]
                    elif no != 0:
                        print("Nomor profil tidak valid!")
                        continue
                durasi = int(input(f"Masukkan durasi penyiraman manual (1-{durasi_maksimum} detik) : "))
                if durasi < 1 or durasi > durasi_maksimum:
                    print(f"[FAILSAFE] Durasi harus antara 1 hingga {durasi_maksimum} detik (Over-Watering Protection).")
                else:
                    for p in target:
                        t, s, u, a = simulasi_data()
                        print(f"\n[{p['nama_tanaman']}] Kelembapan Tanah: {t}%, Air Tandon: {a}")
                        jalankan_pompa(p["nama_tanaman"], "MANUAL", t, a, durasi_target=durasi)
            except ValueError:
                print("Gagal: Input harus berupa angka!")

        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid!")


def tampilkanBanner():
    daftar_aktif = auth_device.get_profil_aktif()
    print("\n======================| Menu |======================")
    print(f"Akun Aktif   : {auth_device.user_aktif}")
    print(f"Profil Aktif ({len(daftar_aktif)}):")
    for p in daftar_aktif:
        print(f"  - {p['nama_tanaman']} (Min: {p['batas_min']}% | Maks: {p['batas_maks']}%)")
    print("-" * 52)
    print("""Pilih menu :
1. Watering Control
2. Sensor Monitor
3. Schedule & Log
4. Kelola Profil Tanaman (Multi-Profil)
0. Logout / Keluar""")
    print("======================| APWS |======================")


def inputMenu():
    pilih = input("Pilih Menu (1/2/3/4/0) : ").strip()

    if pilih == "1":
        menu_watering_control()
        return True

    elif pilih == "2":
        daftar_aktif = auth_device.get_profil_aktif()
        waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n=== Sensor Monitor ({len(daftar_aktif)} Profil Aktif) [{waktu}] ===")
        for p in daftar_aktif:
            t, s, u, a = simulasi_data()
            _, pesan = validasi_data_sensor(t, s, u, a)
            print(f"\n--- {p['nama_tanaman']} (Target: {p['batas_min']}% - {p['batas_maks']}%) ---")
            print(f"  Kelembapan Tanah : {t}% | Suhu: {s}°C | Udara: {u}% | Air Tandon: {a}")
            print(f"  Status Validasi  : {pesan}")
            if t < p["batas_min"]:
                print(f"  [NOTIFIKASI] Tanah kering (< {p['batas_min']}% untuk {p['nama_tanaman']}), disarankan menyiram!")
            if a == "KURANG":
                print("  [NOTIFIKASI] Air tandon menipis, segera isi ulang tandon!")
        return True

    elif pilih == "3":
        menu_schedule_log()
        return True

    elif pilih == "4":
        auth_device.pengaturan_profil()
        return True

    elif pilih == "0":
        auth_device.logout()
        print("Logout berhasil. Kembali ke menu autentikasi...")
        return False

    else:
        print("Input tidak valid, silakan masukkan 1, 2, 3, 4, atau 0.")
        return True


if __name__ == "__main__":
    while True:
        if auth_device.auth_menu():
            while True:
                tampilkanBanner()
                lanjut = inputMenu()

                if not lanjut:
                    break

                input("\nTekan Enter untuk melanjutkan...")
        else:
            print("Aplikasi dimatikan. Sampai jumpa!")
            break