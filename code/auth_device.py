import os
import csv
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

    with open(file_pengguna, "r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            email = row.get("email", "").strip()
            if email == "":
                continue

            # Baca daftar profil (format: Nama|Min|Maks;Nama2|Min|Maks)
            profil_tanaman = []
            for item in row.get("profil_tanaman", "").split(";"):
                bagian = item.split("|")
                if len(bagian) == 3 and bagian[1].isdigit() and bagian[2].isdigit():
                    profil_tanaman.append({
                        "nama_tanaman": bagian[0],
                        "batas_min": int(bagian[1]),
                        "batas_maks": int(bagian[2])
                    })
            if len(profil_tanaman) == 0:
                profil_tanaman = [{"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}]

            # Baca indeks profil aktif (format: 0;1;2)
            aktif_idx = []
            for teks in row.get("profil_aktif_idx", "0").split(";"):
                if teks.strip().isdigit():
                    idx = int(teks.strip())
                    if 0 <= idx < len(profil_tanaman) and idx not in aktif_idx:
                        aktif_idx.append(idx)
            aktif_idx.sort()
            if len(aktif_idx) == 0:
                aktif_idx = [0]

            hasil[email] = {
                "password": row.get("password", ""),
                "profil_tanaman": profil_tanaman,
                "profil_aktif_idx": aktif_idx[:maks_profil_aktif]
            }
    return hasil


def simpan_data_pengguna():
    folder = os.path.dirname(file_pengguna)
    if folder != "":
        os.makedirs(folder, exist_ok=True)

    with open(file_pengguna, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["email", "password", "profil_aktif_idx", "profil_tanaman"])
        writer.writeheader()
        for email in data_pengguna:
            info = data_pengguna[email]
            daftar_teks = []
            for p in info["profil_tanaman"]:
                daftar_teks.append(f"{p['nama_tanaman']}|{p['batas_min']}|{p['batas_maks']}")
            aktif_teks = []
            for i in info["profil_aktif_idx"]:
                aktif_teks.append(str(i))
            writer.writerow({
                "email": email,
                "password": info["password"],
                "profil_aktif_idx": ";".join(aktif_teks),
                "profil_tanaman": ";".join(daftar_teks)
            })


data_pengguna = muat_data_pengguna()


def registrasi():
    print("\n=== Registrasi Akun ===\nKetik 'kembali' untuk batal")
    email = input("Masukkan Email : ").strip()
    if email == "kembali":
        return False
    kata_sandi = input("Masukkan Kata Sandi (min 6 karakter) : ")
    if kata_sandi == "kembali":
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
        "profil_tanaman": [{"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}],
        "profil_aktif_idx": [0]
    }
    simpan_data_pengguna()
    print(f"Registrasi berhasil! Data tersimpan di '{file_pengguna}'. Silakan login.")


def login():
    global user_aktif
    print("\n=== Login Akun ===\nKetik 'kembali' untuk batal")
    email = input("Masukkan Email : ").strip()
    if email == "kembali":
        return False
    kata_sandi = input("Masukkan Kata Sandi : ")
    if kata_sandi == "kembali":
        return False
    if email not in data_pengguna:
        print("Gagal: Email tidak terdaftar!")
        return False
    if data_pengguna[email]["password"] != hash_password(kata_sandi):
        print("Gagal: Kata sandi salah!")
        return False

    user_aktif = email
    daftar_aktif = get_profil_aktif()
    print(f"Login berhasil! Selamat datang, {email}.")
    print(f"Profil aktif ({len(daftar_aktif)}/{maks_profil_aktif}):")
    for p in daftar_aktif:
        print(f"  - {p['nama_tanaman']} ({p['batas_min']}% - {p['batas_maks']}%)")
    return True


def logout():
    global user_aktif
    user_aktif = None


def get_profil_aktif():
    if user_aktif is None or user_aktif not in data_pengguna:
        return [{"nama_tanaman": "Tanaman Umum", "batas_min": 40, "batas_maks": 70}]
    akun = data_pengguna[user_aktif]
    hasil = []
    for i in akun["profil_aktif_idx"]:
        if 0 <= i < len(akun["profil_tanaman"]):
            hasil.append(akun["profil_tanaman"][i])
    return hasil


def tampilkan_daftar_profil():
    akun = data_pengguna[user_aktif]
    daftar = akun["profil_tanaman"]
    aktif_idx = akun["profil_aktif_idx"]
    print(f"\n=== Daftar Profil Tanaman ({user_aktif} | Aktif: {len(aktif_idx)}/{maks_profil_aktif}) ===")
    for i in range(len(daftar)):
        p = daftar[i]
        status = " [AKTIF]" if i in aktif_idx else ""
        print(f"{i + 1}. {p['nama_tanaman']} | Min: {p['batas_min']}% - Maks: {p['batas_maks']}%{status}")


def pengaturan_profil():
    while True:
        tampilkan_daftar_profil()
        print("-" * 50)
        print(f"1. Aktifkan / Nonaktifkan Profil (Maks {maks_profil_aktif} Aktif)")
        print("2. Tambah Profil")   
        print("3. Edit Profil")
        print("4. Hapus Profil")
        print("0. Kembali")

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
            nama = input("Nama tanaman baru : ").strip()
            if nama == "" or "|" in nama or ";" in nama:
                print("Gagal: Nama tidak boleh kosong atau berisi '|' dan ';'.")
                continue
            try:
                b_min = int(input("Batas minimum (0-99%)  : "))
                b_maks = int(input("Batas maksimum (1-100%): "))
            except ValueError:
                print("Gagal: Ambang batas harus berupa angka!")
                continue
            if 0 <= b_min < b_maks <= 100:
                daftar.append({"nama_tanaman": nama, "batas_min": b_min, "batas_maks": b_maks})
                if input("Langsung aktifkan juga? (y/n) : ").strip().lower() == "y":
                    if len(aktif_idx) >= maks_profil_aktif:
                        print(f"Batas maksimal {maks_profil_aktif} profil aktif sudah penuh.")
                    else:
                        aktif_idx.append(len(daftar) - 1)
                simpan_data_pengguna()
                print(f"Profil '{nama}' berhasil ditambahkan!")
            else:
                print("Gagal: Batas minimum harus lebih kecil dari maksimum (0-100%).")

        elif pilih == "3":
            try:
                no = int(input("Nomor profil yang diubah : "))
                if not (1 <= no <= len(daftar)):
                    print("Nomor profil tidak ditemukan.")
                    continue
                target = daftar[no - 1]
                nama = input(f"Nama baru (kosong = '{target['nama_tanaman']}') : ").strip()
                if "|" in nama or ";" in nama:
                    print("Gagal: Nama tidak boleh berisi '|' atau ';'.")
                    continue
                b_min = int(input("Batas minimum baru (0-99%)  : "))
                b_maks = int(input("Batas maksimum baru (1-100%): "))
            except ValueError:
                print("Gagal: Input harus berupa angka!")
                continue
            if 0 <= b_min < b_maks <= 100:
                if nama != "":
                    target["nama_tanaman"] = nama
                target["batas_min"] = b_min
                target["batas_maks"] = b_maks
                simpan_data_pengguna()
                print("Profil berhasil diperbarui!")
            else:
                print("Gagal: Batas minimum harus lebih kecil dari maksimum (0-100%).")

        elif pilih == "4":
            if len(daftar) <= 1:
                print("Gagal: Minimal harus ada 1 profil tanaman.")
                continue
            try:
                no = int(input("Nomor profil yang dihapus : "))
            except ValueError:
                print("Gagal: Input harus berupa angka!")
                continue
            if 1 <= no <= len(daftar):
                idx_hapus = no - 1
                terhapus = daftar.pop(idx_hapus)
                aktif_baru = []
                for i in aktif_idx:
                    if i < idx_hapus:
                        aktif_baru.append(i)
                    elif i > idx_hapus:
                        aktif_baru.append(i - 1)
                akun["profil_aktif_idx"] = aktif_baru if len(aktif_baru) > 0 else [0]
                simpan_data_pengguna()
                print(f"Profil '{terhapus['nama_tanaman']}' berhasil dihapus.")
            else:
                print("Nomor profil tidak ditemukan.")

        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid!")


def auth_menu():
    while True:
        print("\n================| Autentikasi APWS |================")
        print(f"Akun tersimpan: {len(data_pengguna)} akun")
        print("1. Login\n2. Registrasi\n0. Keluar Aplikasi")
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
            print("Pilihan tidak valid, masukkan 1, 2, atau 0.")