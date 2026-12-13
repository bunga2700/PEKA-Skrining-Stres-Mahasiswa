UKT_BERAT = (
    "UKT Golongan 5-6 (Rp 5jt - 8jt)",
    "UKT Golongan 7-8 (> Rp 9jt)",
)

ATURAN = [
    ("T1", "durasi tidur 7 jam atau lebih",
     lambda m, f: m["durasi_tidur_harian_jam"] >= 7, "tidur_cukup", 0),
    ("T2", "durasi tidur lebih dari 6 dan kurang dari 7 jam",
     lambda m, f: 6 < m["durasi_tidur_harian_jam"] < 7, "tidur_kurang", 1),
    ("T3", "durasi tidur 6 jam atau kurang",
     lambda m, f: m["durasi_tidur_harian_jam"] <= 6, "tidur_tidak_cukup", 2),

    ("K1", "kecemasan akademik skor 1 sampai 2",
     lambda m, f: m["skor_kecemasan_akademik"] < 3, "kecemasan_rendah", 0),
    ("K2", "kecemasan akademik skor 3",
     lambda m, f: 3 <= m["skor_kecemasan_akademik"] < 4, "kecemasan_sedang", 1),
    ("K3", "kecemasan akademik skor 4 sampai 5",
     lambda m, f: m["skor_kecemasan_akademik"] >= 4, "kecemasan_tinggi", 2),

    ("F1", "tekanan finansial skor 1 sampai 2",
     lambda m, f: m["skor_tekanan_finansial"] < 3, "finansial_rendah", 0),
    ("F2", "tekanan finansial skor 3",
     lambda m, f: 3 <= m["skor_tekanan_finansial"] < 4, "finansial_sedang", 1),
    ("F3", "tekanan finansial skor 4 sampai 5",
     lambda m, f: m["skor_tekanan_finansial"] >= 4, "finansial_tinggi", 2),

    ("G1", "screen time kurang dari 6,5 jam",
     lambda m, f: m["durasi_layar_harian_jam"] < 6.5, "layar_rendah", 0),
    ("G2", "screen time 6,5 jam sampai kurang dari 10 jam",
     lambda m, f: 6.5 <= m["durasi_layar_harian_jam"] < 10, "layar_sedang", 1),
    ("G3", "screen time 10 jam atau lebih",
     lambda m, f: m["durasi_layar_harian_jam"] >= 10, "layar_tinggi", 2),

    ("B1", "beban 14 SKS atau kurang",
     lambda m, f: m["beban_sks_semester_ini"] <= 14, "sks_ringan", 0),
    ("B2", "beban 15 sampai 21 SKS",
     lambda m, f: 14 < m["beban_sks_semester_ini"] < 22, "sks_sedang", 1),
    ("B3", "beban 22 SKS atau lebih",
     lambda m, f: m["beban_sks_semester_ini"] >= 22, "sks_berat", 2),

    ("U1", "UKT golongan 5-6 atau 7-8 dan tekanan finansial tinggi",
     lambda m, f: m["golongan_ukt"] in UKT_BERAT and "finansial_tinggi" in f,
     "beban_ukt_berat", 1),

    ("S0", "semester dicatat tetapi tidak mengubah kelas risiko",
     lambda m, f: True, "semester_dicatat", 0),
]

ATURAN_KELAS = [
    ("R1", 0, 3, "Rendah"),
    ("R2", 4, 7, "Sedang"),
    ("R3", 8, 11, "Tinggi"),
]


def prediksi_sp(masukan):
    fakta = set()
    terpakai = set()
    jejak = []
    total = 0
    berubah = True
    while berubah:
        berubah = False
        for kode, uraian, syarat, hasil, poin in ATURAN:
            if kode in terpakai:
                continue
            if syarat(masukan, fakta):
                terpakai.add(kode)
                fakta.add(hasil)
                total += poin
                jejak.append(f"{kode}: {uraian} (+{poin} poin)")
                berubah = True

    kelas = None
    for kode, bawah, atas, nama in ATURAN_KELAS:
        if bawah <= total <= atas:
            kelas = nama
            jejak.append(f"{kode}: total {total} poin berada di {bawah} sampai {atas} sehingga kelas {nama}")
    return {"kelas": kelas, "jejak": jejak}