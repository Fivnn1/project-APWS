import os
import csv
import json
import hashlib

file_pengguna = "data/data_pengguna.csv"
maks_profil_aktif = 5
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
                    raw_aktif = json.loads(row.get("profil_aktif_idx", "0"))
                    aktif_idx = [raw_aktif] if isinstance(raw_aktif, int) else raw_aktif
                except (json.JSONDecodeError, TypeError):
                    aktif_idx = [0]

                aktif_idx = sorted(
                    {i for i in aktif_idx if isinstance(i, int) and 0 <= i < len(profil_tanaman)}
                )[:maks_profil_aktif] or [0]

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
                "profil_aktif_idx": json.dumps(info["profil_aktif_idx"]),
                "profil_tanaman": json.dumps(info["profil_tanaman"])
            })


# Muat data akun dari CSV saat aplikasi pertama kali dijalankan
data_pengguna = muat_data_pengguna()


def registrasi():
    print("\n=== Registrasi Akun ===")
    print("Ketik 'kembali' untuk kembali ke menu utama")
    email = input("Masukkan Email : ").strip()
    if email == 'kembali':
        return False
    print("\nKata sandi minimal 6 karakter")
    kata_sandi = input("Masukkan Kata Sandi : ")
    if kata_sandi == 'kembali':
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
        "profil_aktif_idx": [0]
    }
    simpan_data_pengguna()
    print(f"Registrasi berhasil! Data akun tersimpan di '{file_pengguna}'. Silakan login.")


def login():
    global user_aktif
    print("\n=== Login Akun ===")
    print("Ketik 'kembali' untuk kembali ke menu utama")
    email = input("Masukkan Email : ").strip()
    if email == 'kembali':
        return False
    kata_sandi = input("Masukkan Kata Sandi : ")
    if kata_sandi == 'kembali':
        return False

    if email not in data_pengguna:
        print("Gagal: Email tidak terdaftar!")
        return False

    if data_pengguna[email]["password"] == hash_password(kata_sandi):
        user_aktif = email
        daftar_aktif = get_profil_aktif()
        ringkasan = ", ".join(f"{p['nama_tanaman']} ({p['batas_min']}%-{p['batas_maks']}%)" for p in daftar_aktif)
        print(f"Login berhasil! Selamat datang, {email}.")
        print(f"Profil aktif ({len(daftar_aktif)}/{maks_profil_aktif}): {ringkasan}")
        return True
    else:
        print("Gagal: Kata sandi salah!")
        return False


def logout():
    global user_aktif
    user_aktif = None


def get_profil_aktif():
    if user_aktif is None or user_aktif not in data_pengguna:
        return [{"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}]
    akun = data_pengguna[user_aktif]
    return [akun["profil_tanaman"][i] for i in akun["profil_aktif_idx"] if 0 <= i < len(akun["profil_tanaman"])]


def tampilkan_daftar_profil():
    akun = data_pengguna[user_aktif]
    daftar = akun["profil_tanaman"]
    aktif_idx = akun["profil_aktif_idx"]

    print(f"\n=== Daftar Profil Tanaman ({user_aktif} | Aktif: {len(aktif_idx)}/{maks_profil_aktif}) ===")
    for i, profil in enumerate(daftar):
        status = " [AKTIF]" if i in aktif_idx else ""
        print(f"{i + 1}. {profil['nama_tanaman']} | Min: {profil['batas_min']}% - Maks: {profil['batas_maks']}%{status}")


def pengaturan_profil():
    while True:
        tampilkan_daftar_profil()
        print("-" * 50)
        print(f"1. Aktifkan / Nonaktifkan Profil (Maks {maks_profil_aktif} Aktif)")
        print("2. Tambah Profil Tanaman Baru")
        print("3. Edit Profil Tanaman")
        print("4. Hapus Profil Tanaman")
        print("0. Kembali ke Menu Utama")

        akun = data_pengguna[user_aktif]
        daftar = akun["profil_tanaman"]
        aktif_idx = akun["profil_aktif_idx"]

        pilih = input("Pilih menu (1/2/3/4/0) : ").strip()

        if pilih == "1":
            for item in input("Nomor profil (pisah koma jika >1, misal 1,2) : ").split(","):
                if not item.strip().isdigit():
                    continue
                idx = int(item.strip()) - 1
                if not (0 <= idx < len(daftar)):
                    print(f"Nomor profil '{idx + 1}' tidak ditemukan.")
                elif idx in aktif_idx:
                    if len(aktif_idx) <= 1:
                        print("Gagal: Minimal 1 profil harus tetap aktif!")
                    else:
                        aktif_idx.remove(idx)
                        print(f"Profil '{daftar[idx]['nama_tanaman']}' dinonaktifkan.")
                elif len(aktif_idx) >= maks_profil_aktif:
                    print(f"Gagal: Maksimal {maks_profil_aktif} profil aktif bersamaan!")
                else:
                    aktif_idx.append(idx)
                    aktif_idx.sort()
                    print(f"Profil '{daftar[idx]['nama_tanaman']}' diaktifkan!")
            simpan_data_pengguna()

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
                    if input("Langsung aktifkan profil ini juga? (y/n) : ").strip().lower() == "y":
                        if len(aktif_idx) >= maks_profil_aktif:
                            print(f"Profil ditambahkan, tapi batas maksimal {maks_profil_aktif} profil aktif sudah penuh.")
                        else:
                            aktif_idx.append(len(daftar) - 1)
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
                    akun["profil_aktif_idx"] = [
                        i - 1 if i > idx_hapus else i
                        for i in aktif_idx if i != idx_hapus
                    ] or [0]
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