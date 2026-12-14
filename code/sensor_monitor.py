import random

# Ambang batas pembacaan data sensor
rentang_kelembapan_tanah = (0, 100)
rentang_suhu = (10.0, 50.0)
rentang_kelembapan_udara = (0, 100)
opsi_level_air = ["CUKUP", "KURANG"]


# Fungsi untuk memvalidasi data yang didapat dari sensor
def validasi_data_sensor(kelembapan_tanah, suhu, kelembapan_udara, level_air):
    if type(kelembapan_tanah) not in (int, float):
        return False, "Data kelembapan tanah harus berupa angka!"
    if kelembapan_tanah < rentang_kelembapan_tanah[0] or kelembapan_tanah > rentang_kelembapan_tanah[1]:
        return False, "Data kelembapan tanah tidak valid!"
    
    if type(suhu) not in (int, float):
        return False, "Data suhu harus berupa angka!"
    if suhu < rentang_suhu[0] or suhu > rentang_suhu[1]:
        return False, "Data suhu tidak valid!"
    
    if type(kelembapan_udara) not in (int, float):
        return False, "Data kelembapan udara harus berupa angka!"
    if kelembapan_udara < rentang_kelembapan_udara[0] or kelembapan_udara > rentang_kelembapan_udara[1]:
        return False, "Data kelembapan udara tidak valid!"
    
    if type(level_air) != str:
        return False, "Data level air harus berupa kata!"
    if level_air not in (opsi_level_air):
        return False, "Data level air tidak valid!"
    
    return True, "Data sensor valid."


# Fungsi untuk membuat simulasi data sensor
def simulasi_data():
    tanah = random.randint(rentang_kelembapan_tanah[0], rentang_kelembapan_tanah[1])
    suhu = round(random.uniform(rentang_suhu[0], rentang_suhu[1]), 1)
    udara = random.randint(rentang_kelembapan_udara[0], rentang_kelembapan_udara[1])
    air = random.choice(["CUKUP", "CUKUP", "CUKUP", "KURANG"])
    
    return tanah, suhu, udara, air
