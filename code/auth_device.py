import os
import csv
import json
import hashlib

file_pengguna = "data/data_pengguna.csv"
user_aktif = None


def hash_password(kata_sandi):
    return hashlib.sha256(kata_sandi.encode()).hexdigest()


def muat_data_pengguna():
    hasil = {}
    if not os.path.exists(file_pengguna):
        return hasil

    try:
        with open(file_pengguna, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                email = row.get("email", "").strip()
                if not email:
                    continue

                try:
                    profil_tanaman = json.loads(row.get("profil_tanaman", "[]"))
                except json.JSONDecodeError:
                    profil_tanaman = []

                if not profil_tanaman:
                    profil_tanaman = [
                        {"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}
                    ]

                try:
                    aktif_idx = int(row.get("profil_aktif_idx", 0))
                except ValueError:
                    aktif_idx = 0

                if aktif_idx < 0 or aktif_idx >= len(profil_tanaman):
                    aktif_idx = 0

                hasil[email] = {
                    "password": row.get("password", ""),
                    "profil_tanaman": profil_tanaman,
                    "profil_aktif_idx": aktif_idx
                }
    except OSError as e:
        print(f"Peringatan: Gagal membaca file data pengguna ({e}).")

    return hasil


def simpan_data_pengguna():
    folder = os.path.dirname(file_pengguna)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(file_pengguna, mode="w", newline="", encoding="utf-8") as file:
        fieldnames = ["email", "password", "profil_aktif_idx", "profil_tanaman"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for email, info in data_pengguna.items():
            writer.writerow({
                "email": email,
                "password": info["password"],
                "profil_aktif_idx": info["profil_aktif_idx"],
                "profil_tanaman": json.dumps(info["profil_tanaman"])
            })


# Muat data akun dari CSV saat aplikasi pertama kali dijalankan
data_pengguna = muat_data_pengguna()


def registrasi():
    print("\n=== Registrasi Akun ===")
    print("Ketik 'kembali' untuk kembali ke menu utama")
    email = input("Masukkan Email : ").strip()
    if email == 'kembali' :
            return False
    print("\nKata sandi minimal 6 karakter")
    kata_sandi = input("Masukkan Kata Sandi : ")
    if kata_sandi == 'kembali' :
            return False

    if "@" not in email or "." not in email:
        print("Gagal: Format email tidak valid!")
        return

    if email in data_pengguna:
        print("Gagal: Email sudah terdaftar!")
        return

    if len(kata_sandi) < 6:
        print("Gagal: Kata sandi minimal 6 karakter!")
        return

    data_pengguna[email] = {
        "password": hash_password(kata_sandi),
        "profil_tanaman": [
            {
                "nama_tanaman": "Tanaman Umum",
                "batas_min": 40,
                "batas_maks": 70
            }
        ],
        "profil_aktif_idx": 0
    }
    simpan_data_pengguna()
    print(f"Registrasi berhasil! Data akun tersimpan di '{file_pengguna}'. Silakan login.")


def login():
    global user_aktif
    print("\n=== Login Akun ===")
    print("Ketik 'kembali' untuk kembali ke menu utama")
    email = input("Masukkan Email : ").strip()
    if email == 'kembali' :
        return False
    kata_sandi = input("Masukkan Kata Sandi : ")
    if kata_sandi == 'kembali' :
        return False

    if email not in data_pengguna:
        print("Gagal: Email tidak terdaftar!")
        return False

    if data_pengguna[email]["password"] == hash_password(kata_sandi):
        user_aktif = email
        profil = get_profil_aktif()
        print(f"Login berhasil! Selamat datang, {email}.")
        print(f"Profil tanaman aktif saat ini: {profil['nama_tanaman']} ({profil['batas_min']}% - {profil['batas_maks']}%)")
        return True
    else:
        print("Gagal: Kata sandi salah!")
        return False


def logout():
    global user_aktif
    user_aktif = None


def get_profil_aktif():
    if user_aktif is None or user_aktif not in data_pengguna:
        return {"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}
    akun = data_pengguna[user_aktif]
    idx = akun["profil_aktif_idx"]
    return akun["profil_tanaman"][idx]


def tampilkan_daftar_profil():
    akun = data_pengguna[user_aktif]
    daftar = akun["profil_tanaman"]
    aktif_idx = akun["profil_aktif_idx"]

    print(f"\n=== Daftar Profil Tanaman ({user_aktif}) ===")
    for i, profil in enumerate(daftar):
        status = " [AKTIF]" if i == aktif_idx else ""
        print(f"{i + 1}. {profil['nama_tanaman']} | Min: {profil['batas_min']}% - Maks: {profil['batas_maks']}%{status}")


def pengaturan_profil():
    while True:
        tampilkan_daftar_profil()
        print("-" * 50)
        print("1. Pilih / Ganti Profil Tanaman Aktif")
        print("2. Tambah Profil Tanaman Baru")
        print("3. Edit Profil Tanaman")
        print("4. Hapus Profil Tanaman")
        print("0. Kembali ke Menu Utama")

        akun = data_pengguna[user_aktif]
        daftar = akun["profil_tanaman"]

        pilih = input("Pilih menu (1/2/3/4/0) : ").strip()

        if pilih == "1":
            try:
                nomor = int(input("Masukkan nomor profil yang ingin diaktifkan : "))
                if 1 <= nomor <= len(daftar):
                    akun["profil_aktif_idx"] = nomor - 1
                    simpan_data_pengguna()
                    profil = get_profil_aktif()
                    print(f"Profil '{profil['nama_tanaman']}' sekarang aktif!")
                else:
                    print("Nomor profil tidak ditemukan.")
            except ValueError:
                print("Gagal: Input harus berupa angka!")

        elif pilih == "2":
            nama_baru = input("Masukkan nama tanaman baru : ").strip()
            if not nama_baru:
                print("Gagal: Nama tanaman tidak boleh kosong!")
                continue
            try:
                min_baru = int(input("Masukkan batas kelembapan minimum (0-99%)  : "))
                maks_baru = int(input("Masukkan batas kelembapan maksimum (1-100%) : "))
                if 0 <= min_baru < maks_baru <= 100:
                    daftar.append({
                        "nama_tanaman": nama_baru,
                        "batas_min": min_baru,
                        "batas_maks": maks_baru
                    })
                    aktifkan = input("Langsung aktifkan profil ini? (y/n) : ").strip().lower()
                    if aktifkan == "y":
                        akun["profil_aktif_idx"] = len(daftar) - 1
                    simpan_data_pengguna()
                    print(f"Profil '{nama_baru}' berhasil ditambahkan!")
                else:
                    print("Gagal: Batas minimum harus lebih kecil dari maksimum (rentang 0-100%).")
            except ValueError:
                print("Gagal: Input ambang batas harus berupa angka!")

        elif pilih == "3":
            try:
                nomor = int(input("Masukkan nomor profil yang ingin diubah : "))
                if 1 <= nomor <= len(daftar):
                    target = daftar[nomor - 1]
                    nama_baru = input(f"Nama baru (kosongkan jika tetap '{target['nama_tanaman']}') : ").strip()
                    min_baru = int(input("Masukkan batas kelembapan minimum baru (0-99%)  : "))
                    maks_baru = int(input("Masukkan batas kelembapan maksimum baru (1-100%) : "))

                    if 0 <= min_baru < maks_baru <= 100:
                        if nama_baru:
                            target["nama_tanaman"] = nama_baru
                        target["batas_min"] = min_baru
                        target["batas_maks"] = maks_baru
                        simpan_data_pengguna()
                        print("Profil tanaman berhasil diperbarui!")
                    else:
                        print("Gagal: Batas minimum harus lebih kecil dari maksimum (rentang 0-100%).")
                else:
                    print("Nomor profil tidak ditemukan.")
            except ValueError:
                print("Gagal: Input harus berupa angka!")

        elif pilih == "4":
            if len(daftar) <= 1:
                print("Gagal: Akun minimal harus memiliki 1 profil tanaman.")
                continue
            try:
                nomor = int(input("Masukkan nomor profil yang ingin dihapus : "))
                if 1 <= nomor <= len(daftar):
                    idx_hapus = nomor - 1
                    terhapus = daftar.pop(idx_hapus)

                    if idx_hapus == akun["profil_aktif_idx"]:
                        akun["profil_aktif_idx"] = 0
                    elif idx_hapus < akun["profil_aktif_idx"]:
                        akun["profil_aktif_idx"] -= 1

                    simpan_data_pengguna()
                    print(f"Profil '{terhapus['nama_tanaman']}' berhasil dihapus.")
                else:
                    print("Nomor profil tidak ditemukan.")
            except ValueError:
                print("Gagal: Input harus berupa angka!")

        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid!")


def auth_menu():
    while True:
        print("\n================| Autentikasi APWS |================")
        print(f"Akun tersimpan: {len(data_pengguna)} akun")
        print("""Pilih menu :
1. Login
2. Registrasi
0. Keluar Aplikasi""")
        print("====================================================")

        pilih = input("Pilih menu (1/2/0) : ").strip()

        if pilih == "1":
            if login():
                return True
        elif pilih == "2":
            registrasi()
        elif pilih == "0":
            return False
        else:
            print("Pilihan tidak valid, silakan masukkan 1, 2, atau 0.")
