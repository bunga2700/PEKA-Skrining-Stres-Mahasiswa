import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import streamlit as st

from prediksi import muat_konfigurasi, muat_model, prediksi_risiko

try:
    from sistem_pakar import prediksi_sp
except ImportError:
    prediksi_sp = None

FOLDER = Path(__file__).parent

LABEL = {
    "golongan_ukt": "Golongan UKT",
    "skor_tekanan_finansial": "Tekanan finansial",
    "skor_kecemasan_akademik": "Kecemasan akademik",
    "beban_sks_semester_ini": "Beban SKS semester ini",
    "semester_studi": "Semester",
    "durasi_layar_harian_jam": "Screen time per hari (jam)",
    "durasi_tidur_harian_jam": "Durasi tidur per hari (jam)",
}

FITUR_SKOR = ["skor_tekanan_finansial", "skor_kecemasan_akademik"]
FITUR_JAM = ["durasi_layar_harian_jam", "durasi_tidur_harian_jam"]

SKS_MINIMAL = 6
SKS_MAKSIMAL = 24
JAM_MAKSIMAL = 24.0

CONTOH = {
    "Profil skor rendah": {
        "ukt": 0,
        "skor_tekanan_finansial": 1,
        "skor_kecemasan_akademik": 1,
        "beban_sks_semester_ini": 14,
        "semester_studi": 3,
        "durasi_layar_harian_jam": 5.0,
        "durasi_tidur_harian_jam": 8.0,
    },
    "Profil skor tengah": {
        "ukt": 2,
        "skor_tekanan_finansial": 3,
        "skor_kecemasan_akademik": 3,
        "beban_sks_semester_ini": 20,
        "semester_studi": 6,
        "durasi_layar_harian_jam": 8.5,
        "durasi_tidur_harian_jam": 6.0,
    },
    "Profil skor tinggi": {
        "ukt": 3,
        "skor_tekanan_finansial": 5,
        "skor_kecemasan_akademik": 5,
        "beban_sks_semester_ini": 24,
        "semester_studi": 8,
        "durasi_layar_harian_jam": 12.0,
        "durasi_tidur_harian_jam": 4.0,
    },
}

TAMPILAN_KELAS = {
    "Rendah": st.success,
    "Sedang": st.warning,
    "Tinggi": st.error,
}


@st.cache_resource(show_spinner="Memuat model...")
def muat_semua():
    konfigurasi = muat_konfigurasi()
    model = muat_model()
    with open(FOLDER / "model" / "metadata.json", encoding="utf-8") as file:
        versi_model = json.load(file)["versi_scikit_learn"]
    return konfigurasi, model, versi_model


def cari_kesalahan(masukan):
    kesalahan = []

    for nama in FITUR_JAM:
        if not 0 <= masukan[nama] <= JAM_MAKSIMAL:
            kesalahan.append(f"{LABEL[nama]} harus antara 0 dan {JAM_MAKSIMAL:g} jam.")

    total_jam = masukan["durasi_layar_harian_jam"] + masukan["durasi_tidur_harian_jam"]
    if total_jam > JAM_MAKSIMAL:
        kesalahan.append("Screen time + durasi tidur tidak boleh lebih dari 24 jam per hari.")

    sks = masukan["beban_sks_semester_ini"]
    if not SKS_MINIMAL <= sks <= SKS_MAKSIMAL:
        kesalahan.append(f"Beban SKS harus antara {SKS_MINIMAL} dan {SKS_MAKSIMAL}.")

    return kesalahan


def cari_nilai_luar_rentang(masukan, konfigurasi):
    peringatan = []
    for nama, (bawah, atas) in konfigurasi["rentang_numerik"].items():
        if nama in masukan and not bawah <= masukan[nama] <= atas:
            peringatan.append(
                f"{LABEL[nama]} = {masukan[nama]:g} di luar rentang data latih "
                f"({bawah:g} sampai {atas:g})."
            )
    return peringatan


def hitung_faktor(model, konfigurasi, masukan, kelas, jumlah=3):
    fitur = konfigurasi["fitur_skenario_a"]
    kolom_kelas = list(model.classes_).index(kelas)

    data_asli = pd.DataFrame([masukan])[fitur]
    peluang_asli = model.predict_proba(data_asli)[0][kolom_kelas]

    selisih_per_fitur = []
    for nama in fitur:
        if nama == "golongan_ukt":
            nilai_umum = konfigurasi["opsi_golongan_ukt"]
        else:
            bawah, atas = konfigurasi["rentang_numerik"][nama]
            nilai_umum = np.linspace(bawah, atas, 9)

        data = pd.concat([data_asli] * len(nilai_umum), ignore_index=True)
        data[nama] = nilai_umum
        peluang_rata_rata = model.predict_proba(data)[:, kolom_kelas].mean()
        selisih_per_fitur.append((nama, peluang_asli - peluang_rata_rata))

    selisih_per_fitur.sort(key=lambda pasangan: pasangan[1], reverse=True)
    faktor = [(nama, selisih) for nama, selisih in selisih_per_fitur if selisih >= 0.01]
    return faktor[:jumlah]


def tulis_nilai(nama, nilai):
    if nama == "golongan_ukt":
        return nilai
    return f"{nilai:g}"


def siapkan_nilai_awal(konfigurasi):
    rentang = konfigurasi["rentang_numerik"]
    nilai_awal = {
        "golongan_ukt": konfigurasi["opsi_golongan_ukt"][0],
        "skor_tekanan_finansial": round(sum(rentang["skor_tekanan_finansial"]) / 2),
        "skor_kecemasan_akademik": round(sum(rentang["skor_kecemasan_akademik"]) / 2),
        "beban_sks_semester_ini": 18,
        "semester_studi": int(rentang["semester_studi"][0]),
        "durasi_layar_harian_jam": 6.0,
        "durasi_tidur_harian_jam": 7.0,
    }
    for nama, nilai in nilai_awal.items():
        st.session_state.setdefault(f"isian_{nama}", nilai)


def terapkan_contoh(opsi_ukt):
    contoh = CONTOH.get(st.session_state["contoh"])
    if contoh is None:
        return

    urutan_ukt = min(contoh["ukt"], len(opsi_ukt) - 1)
    st.session_state["isian_golongan_ukt"] = opsi_ukt[urutan_ukt]

    for nama, nilai in contoh.items():
        if nama != "ukt":
            st.session_state[f"isian_{nama}"] = nilai


def tampilkan_form(konfigurasi):
    rentang = konfigurasi["rentang_numerik"]
    opsi_ukt = konfigurasi["opsi_golongan_ukt"]

    st.selectbox(
        "Contoh cepat (opsional, untuk mencoba)",
        ["(isi manual)"] + list(CONTOH),
        key="contoh",
        on_change=terapkan_contoh,
        args=(opsi_ukt,),
    )

    with st.form("form_skrining"):
        st.subheader("Isi data kamu")
        st.selectbox(LABEL["golongan_ukt"], opsi_ukt, key="isian_golongan_ukt")

        kolom_kiri, kolom_kanan = st.columns(2)

        with kolom_kiri:
            for nama in FITUR_SKOR:
                bawah, atas = int(rentang[nama][0]), int(rentang[nama][1])
                st.slider(
                    f"{LABEL[nama]} ({bawah} = rendah, {atas} = tinggi)",
                    bawah,
                    atas,
                    key=f"isian_{nama}",
                )
            st.number_input(
                LABEL["beban_sks_semester_ini"],
                SKS_MINIMAL,
                SKS_MAKSIMAL,
                step=1,
                key="isian_beban_sks_semester_ini",
            )
            st.number_input(LABEL["semester_studi"], 1, 20, step=1, key="isian_semester_studi")

        with kolom_kanan:
            for nama in FITUR_JAM:
                st.number_input(LABEL[nama], 0.0, JAM_MAKSIMAL, step=0.5, key=f"isian_{nama}")
            st.caption("Isi rata-rata per hari dalam sebulan terakhir. Data tidak disimpan.")

        return st.form_submit_button("Lihat hasil skrining", type="primary")


def beri_label_peluang(peluang):
    if peluang >= 0.70:
        return "sangat mungkin"
    if peluang >= 0.40:
        return "mungkin"
    if peluang >= 0.05:
        return "kecil kemungkinannya"
    return "sangat kecil kemungkinannya"


def tulis_peluang(peluang):
    if peluang < 0.05:
        return "kurang dari 5%"
    if peluang > 0.95:
        return "lebih dari 95%"
    return f"sekitar {round(peluang * 20) * 5}%"


def tampilkan_probabilitas(konfigurasi, hasil):
    for kelas in konfigurasi["kelas"]:
        peluang = hasil["probabilitas"].get(kelas, 0.0)
        st.write(f"{kelas}: **{beri_label_peluang(peluang)}** ({tulis_peluang(peluang)})")
        st.progress(min(max(peluang, 0.0), 1.0))
    st.caption(
        "Angka dibulatkan dan dibaca sebagai kecenderungan model, bukan kepastian. "
        "Decision Tree memberi angka yang kasar, jadi kurang dari 5% tidak berarti mustahil."
    )


def tampilkan_faktor(model, konfigurasi, masukan, kelas):
    st.markdown("**Faktor yang paling mendukung hasil ini**")
    faktor = hitung_faktor(model, konfigurasi, masukan, kelas)

    if not faktor:
        st.write("Tidak ada satu faktor yang menonjol; hasilnya muncul dari gabungan beberapa faktor.")
        return

    for nama, selisih in faktor:
        st.write(
            f"- {LABEL[nama]} ({tulis_nilai(nama, masukan[nama])}): menambah peluang "
            f"'{kelas}' sekitar {selisih * 100:.0f} poin persen dibanding nilai umum."
        )
    st.caption("Ini pola yang dipelajari model, bukan sebab-akibat.")


def tampilkan_saran(kelas):
    if kelas == "Tinggi":
        st.error(
            "**Saran:** hubungi layanan konseling di kampusmu, atau bicarakan dengan orang yang "
            "kamu percaya. Jika kamu merasa sangat tertekan atau berpikir untuk menyakiti diri "
            "sendiri, hubungi **119 ekstensi 8** (Healing119, layanan Kemenkes) atau buka healing119.id."
        )
    elif kelas == "Sedang":
        st.info(
            "**Saran:** perhatikan pola tidur dan beban kegiatan, dan ceritakan ke teman atau "
            "dosen wali bila mulai terasa berat. Isi ulang skrining ini beberapa minggu lagi."
        )
    else:
        st.success("**Saran:** pertahankan kebiasaan baikmu. Tetap jaga tidur dan atur waktu layar.")


def tampilkan_perbandingan(kelas_ml, masukan):
    with st.expander("Bandingkan dengan Sistem Pakar (aturan dari literatur)"):
        if prediksi_sp is None:
            st.write(
                "Modul Sistem Pakar (`sistem_pakar.py`) belum ditemukan. "
                "Letakkan file dari Tiar di folder yang sama dengan `app.py`."
            )
            return

        try:
            hasil_sp = prediksi_sp(masukan)
        except Exception as galat:
            st.error(f"Sistem Pakar gagal dijalankan: {type(galat).__name__}: {galat}")
            return

        kolom_ml, kolom_sp = st.columns(2)
        kolom_ml.metric("Machine Learning", kelas_ml)
        kolom_sp.metric("Sistem Pakar", str(hasil_sp["kelas"]))

        if hasil_sp["kelas"] == kelas_ml:
            st.success("Kedua metode memberi hasil yang sama.")
        else:
            st.warning(
                "Kedua metode berbeda. Ini wajar: ML belajar dari data, "
                "Sistem Pakar memakai aturan dari literatur."
            )

        if hasil_sp["jejak"]:
            st.markdown("**Jejak aturan yang terpicu:**")
            for aturan in hasil_sp["jejak"]:
                st.write(f"- {aturan}")


def tampilkan_hasil(model, konfigurasi, masukan):
    for pesan in cari_nilai_luar_rentang(masukan, konfigurasi):
        st.warning(pesan)

    waktu_mulai = time.perf_counter()
    hasil = prediksi_risiko(model, masukan)
    waktu_ms = (time.perf_counter() - waktu_mulai) * 1000
    kelas = hasil["kelas"]

    st.subheader("Hasil")
    TAMPILAN_KELAS[kelas](f"Tingkat risiko stres: **{kelas}**")

    tampilkan_probabilitas(konfigurasi, hasil)

    if hasil["kasus_batas"]:
        st.warning(
            "**Kasus batas:** dua kelas teratas hampir sama kuat (selisih kurang dari 10 poin). "
            "Anggap hasil ini kurang pasti, dan jangan mengandalkannya saja."
        )

    tampilkan_faktor(model, konfigurasi, masukan, kelas)
    tampilkan_saran(kelas)
    st.caption(f"Waktu prediksi model: {waktu_ms:.1f} ms")
    tampilkan_perbandingan(kelas, masukan)


def tampilkan_galat_model(galat):
    st.error("Model belum bisa dimuat.")
    st.write(f"Jenis galat: `{type(galat).__name__}`")
    st.write(
        f"Versi scikit-learn di komputer ini: `{sklearn.__version__}`. "
        "Samakan dengan versi di `model/metadata.json`, atau minta Sri membuat ulang model "
        "(jalankan notebook di Colab)."
    )


def main():
    st.set_page_config(page_title="Skrining Awal Risiko Stres Mahasiswa", page_icon="🧠", layout="centered")
    st.title("🧠 Skrining Awal Risiko Stres Mahasiswa")
    st.caption("Tugas Besar Kecerdasan Buatan (ILK3107) · Machine Learning: Decision Tree")
    st.info(
        "**Skrining awal, bukan diagnosis.** Hasil hanya gambaran risiko dari pola data. "
        "Untuk penilaian yang tepat, bicarakan dengan konselor atau psikolog."
    )

    try:
        konfigurasi, model, versi_model = muat_semua()
    except Exception as galat:
        tampilkan_galat_model(galat)
        st.stop()

    if versi_model != sklearn.__version__:
        st.warning(
            f"Versi scikit-learn berbeda (model: {versi_model}, komputer ini: {sklearn.__version__}). "
            "Hasil bisa tidak andal. Samakan versinya."
        )

    siapkan_nilai_awal(konfigurasi)
    kirim = tampilkan_form(konfigurasi)
    if not kirim:
        return

    masukan = {nama: st.session_state[f"isian_{nama}"] for nama in konfigurasi["fitur_skenario_a"]}
    kesalahan = cari_kesalahan(masukan)

    if kesalahan:
        for pesan in kesalahan:
            st.error(pesan)
        return

    tampilkan_hasil(model, konfigurasi, masukan)


main()
