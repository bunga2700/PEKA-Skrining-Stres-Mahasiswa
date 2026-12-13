import platform
import time

import numpy as np
import sklearn
from streamlit.testing.v1 import AppTest

from prediksi import muat_konfigurasi, muat_model, prediksi_risiko

JUMLAH_PERCOBAAN_MODEL = 1000
JUMLAH_PERCOBAAN_APLIKASI = 30
TARGET_WAKTU_MS = 1000
TARGET_LANGKAH = 10
FILE_HASIL = "hasil_e2.md"


def buat_masukan_acak(konfigurasi, acak):
    fitur = konfigurasi["fitur_skenario_a"]
    masukan = {"golongan_ukt": str(acak.choice(konfigurasi["opsi_golongan_ukt"]))}

    for nama, (bawah, atas) in konfigurasi["rentang_numerik"].items():
        if nama not in fitur:
            continue
        if "jam" in nama:
            masukan[nama] = float(round(acak.uniform(bawah, atas) * 2) / 2)
        else:
            masukan[nama] = int(acak.integers(int(bawah), int(atas) + 1))

    return masukan


def ukur_waktu_model(model, konfigurasi):
    acak = np.random.default_rng(2026)
    daftar_masukan = [
        buat_masukan_acak(konfigurasi, acak) for _ in range(JUMLAH_PERCOBAAN_MODEL)
    ]

    for masukan in daftar_masukan[:20]:
        prediksi_risiko(model, masukan)

    waktu_ms = []
    for masukan in daftar_masukan:
        mulai = time.perf_counter()
        prediksi_risiko(model, masukan)
        waktu_ms.append((time.perf_counter() - mulai) * 1000)

    return waktu_ms


def ukur_waktu_aplikasi():
    aplikasi = AppTest.from_file("app.py", default_timeout=120).run()
    assert not aplikasi.exception, aplikasi.exception

    nama_contoh = aplikasi.selectbox(key="contoh").options[1:]
    waktu_ms = []

    for urutan in range(JUMLAH_PERCOBAAN_APLIKASI + 1):
        aplikasi.selectbox(key="contoh").select(nama_contoh[urutan % len(nama_contoh)]).run()
        mulai = time.perf_counter()
        aplikasi.button[0].click().run()
        selesai = time.perf_counter()
        assert not aplikasi.exception, aplikasi.exception
        waktu_ms.append((selesai - mulai) * 1000)

    return waktu_ms[1:], aplikasi


def hitung_langkah(aplikasi):
    widget = list(aplikasi.selectbox) + list(aplikasi.slider) + list(aplikasi.number_input)
    jumlah_isian = len([item for item in widget if item.key.startswith("isian_")])
    langkah_manual = jumlah_isian + 1
    langkah_contoh = 1 + 1
    return jumlah_isian, langkah_manual, langkah_contoh


def ringkas(waktu_ms):
    return {
        "rata_rata": float(np.mean(waktu_ms)),
        "median": float(np.median(waktu_ms)),
        "simpangan_baku": float(np.std(waktu_ms)),
        "terkecil": float(np.min(waktu_ms)),
        "p95": float(np.percentile(waktu_ms, 95)),
        "terbesar": float(np.max(waktu_ms)),
    }


def baris_ringkasan(nama, jumlah, ringkasan):
    return (
        f"| {nama} | {jumlah} | {ringkasan['rata_rata']:.1f} | {ringkasan['median']:.1f} | "
        f"{ringkasan['simpangan_baku']:.1f} | {ringkasan['terkecil']:.1f} | "
        f"{ringkasan['p95']:.1f} | {ringkasan['terbesar']:.1f} |"
    )


def status(terpenuhi):
    return "Terpenuhi" if terpenuhi else "Tidak terpenuhi"


def tulis_laporan(model, ringkasan_model, ringkasan_aplikasi, langkah):
    jumlah_isian, langkah_manual, langkah_contoh = langkah
    nama_model = type(model.named_steps["model"]).__name__

    baris = [
        "# Hasil Uji Efisiensi (E2)",
        "",
        "## Lingkungan pengujian",
        "",
        "| Item | Nilai |",
        "|---|---|",
        f"| Tanggal | {time.strftime('%Y-%m-%d %H:%M')} |",
        f"| Sistem operasi | {platform.platform()} |",
        f"| Prosesor | {platform.processor() or 'tidak terbaca'} |",
        f"| Python | {platform.python_version()} |",
        f"| scikit-learn | {sklearn.__version__} |",
        f"| Model | {nama_model} |",
        "",
        "## Waktu prediksi (milidetik)",
        "",
        "| Pengukuran | Percobaan | Rata-rata | Median | Simpangan baku | Terkecil | Persentil 95 | Terbesar |",
        "|---|---|---|---|---|---|---|---|",
        baris_ringkasan("Fungsi prediksi_risiko saja", JUMLAH_PERCOBAAN_MODEL, ringkasan_model),
        baris_ringkasan("Klik tombol sampai hasil lengkap siap", JUMLAH_PERCOBAAN_APLIKASI, ringkasan_aplikasi),
        "",
        "Pengukuran pertama (prediksi_risiko saja) memakai 1.000 masukan acak dalam rentang data latih, "
        "setelah 20 percobaan pemanasan. Pengukuran kedua menjalankan aplikasi lengkap "
        "(prediksi, faktor berpengaruh, dan Sistem Pakar) tanpa waktu penggambaran di browser.",
        "",
        "## Jumlah langkah pengguna",
        "",
        "| Cara memakai | Langkah |",
        "|---|---|",
        f"| Isi manual ({jumlah_isian} isian + 1 klik tombol) | {langkah_manual} |",
        f"| Memakai Contoh cepat (1 pilihan + 1 klik tombol) | {langkah_contoh} |",
        "",
        "## Perbandingan dengan target",
        "",
        "| Kriteria | Target | Hasil | Status |",
        "|---|---|---|---|",
        f"| Waktu prediksi rata-rata | kurang dari {TARGET_WAKTU_MS} ms | "
        f"{ringkasan_model['rata_rata']:.1f} ms | "
        f"{status(ringkasan_model['rata_rata'] < TARGET_WAKTU_MS)} |",
        f"| Waktu klik sampai hasil siap (rata-rata) | kurang dari {TARGET_WAKTU_MS} ms | "
        f"{ringkasan_aplikasi['rata_rata']:.1f} ms | "
        f"{status(ringkasan_aplikasi['rata_rata'] < TARGET_WAKTU_MS)} |",
        f"| Langkah pengguna (isi manual) | {TARGET_LANGKAH} langkah atau kurang | "
        f"{langkah_manual} | {status(langkah_manual <= TARGET_LANGKAH)} |",
        "",
    ]

    with open(FILE_HASIL, "w", encoding="utf-8") as file:
        file.write("\n".join(baris))


def main():
    konfigurasi = muat_konfigurasi()
    model = muat_model()

    print("Mengukur waktu fungsi prediksi_risiko...")
    waktu_model = ukur_waktu_model(model, konfigurasi)

    print("Mengukur waktu aplikasi lengkap...")
    waktu_aplikasi, aplikasi = ukur_waktu_aplikasi()

    langkah = hitung_langkah(aplikasi)
    tulis_laporan(model, ringkas(waktu_model), ringkas(waktu_aplikasi), langkah)

    print(f"Selesai. Hasil tersimpan di {FILE_HASIL}")
    print(f"Rata-rata prediksi_risiko : {np.mean(waktu_model):.1f} ms")
    print(f"Rata-rata klik sampai hasil: {np.mean(waktu_aplikasi):.1f} ms")
    print(f"Langkah isi manual        : {langkah[1]}")


main()
