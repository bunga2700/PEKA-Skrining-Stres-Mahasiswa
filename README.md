# PEKA: Pantau Emosi dan Kondisi Akademik

Aplikasi skrining awal risiko stres mahasiswa (Rendah, Sedang, Tinggi) berbasis Machine Learning, dengan Sistem Pakar sebagai pembanding. Dibuat untuk Tugas Besar Kecerdasan Buatan (ILK3107).

> **Skrining awal, bukan diagnosis.** Untuk penilaian yang tepat, bicarakan dengan konselor atau psikolog.

## Coba sekarang

**https://pekacheck.streamlit.app**

Pilih satu contoh di bagian atas, lalu klik **Lihat hasil skrining**. Jika aplikasi tertidur, klik tombol untuk membangunkannya dan tunggu sekitar satu menit.

## Fitur

- Form 7 isian dengan validasi.
- Kelas risiko beserta peluang tiap kelas.
- Penanda kasus batas (selisih dua peluang teratas kurang dari 10 poin).
- Faktor yang paling mendukung hasil.
- Saran sesuai kelas. Untuk hasil Tinggi: konseling kampus dan Healing119 (119 ekstensi 8).
- Pembanding Sistem Pakar beserta jejak aturannya.

## Isian

Golongan UKT, tekanan finansial (1–5), kecemasan akademik (1–5), beban SKS (6–24), semester (1–20), screen time per hari (jam), dan durasi tidur per hari (jam).

Aturan: screen time dan tidur masing-masing 0–24 jam, dan jumlah keduanya tidak lebih dari 24 jam.

## Cara menjalankan di komputer sendiri

1. Pasang Python 3.12 dan centang "Add python.exe to PATH".
2. Buka Command Prompt di folder proyek, lalu jalankan:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

3. Browser terbuka di http://localhost:8501. Jika diminta email, tekan Enter. Untuk berhenti, tekan Ctrl + C.

Mac atau Linux: ganti perintah kedua dengan `source .venv/bin/activate`.
Lain kali cukup `.venv\Scripts\activate` lalu `streamlit run app.py`.

## Contoh masukan dan keluaran

Contoh diambil dari data latih.

| Contoh | UKT | Sem. | SKS | Layar | Tidur | Finansial | Cemas | Hasil | Peluang (R / S / T) |
|---|---|---|---|---|---|---|---|---|---|
| Rendah | Gol. 5-6 | 10 | 8 | 8,6 jam | 5,4 jam | 4 | 2 | Rendah | 0,78 / 0,22 / 0,00 |
| Sedang | Gol. 3-4 | 5 | 17 | 10,1 jam | 6,8 jam | 3 | 4 | Sedang | 0,00 / 0,91 / 0,09 |
| Tinggi | KIP-Kuliah / Penuh | 10 | 14 | 7,5 jam | 3,8 jam | 3 | 5 | Tinggi | 0,00 / 0,27 / 0,73 |
| Kasus batas | Gol. 3-4 | 10 | 14 | 5,4 jam | 6,9 jam | 4 | 5 | Tinggi (kasus batas) | 0,00 / 0,46 / 0,54 |

Peluang dari Decision Tree bersifat kasar dan berbobot kelas. Bacalah sebagai kecenderungan, bukan kepastian.

## Struktur folder

```
├── app.py               aplikasi Streamlit
├── gaya.css             tampilan
├── requirements.txt     pustaka dengan versi terkunci
├── modul/
│   ├── prediksi.py      fungsi prediksi model
│   └── sistem_pakar.py  Sistem Pakar pembanding
├── data/konfigurasi.json   daftar isian dan rentang nilai
└── model/               model.pkl (Decision Tree) dan metadata.json
```

## Tentang model

- **Utama:** Decision Tree, dipilih karena recall kelas Tinggi lebih besar. Pada alat skrining, mahasiswa berisiko tinggi yang terlewat adalah kesalahan paling merugikan.
- **Pembanding:** Sistem Pakar berbasis aturan dari literatur.
- **Data:** Kaggle, 10.000 baris. Label berasal dari anotasi berbantuan AI, bukan penilaian klinis.

## Keterbatasan

- Peluang Decision Tree kasar, dan faktor yang tampil adalah pola data, bukan sebab-akibat.
- Data latih mencakup semester 1–13. Isian di luar rentang data latih tetap diproses dengan peringatan.
- Aplikasi tidak menyimpan isian pengguna.

## Jika ada masalah

| Masalah | Solusi |
|---|---|
| `python` tidak ditemukan | Pasang Python dan centang PATH, lalu buka terminal baru |
| "Model belum bisa dimuat" | Aktifkan `.venv`, lalu `pip install -r requirements.txt` |
| `activate` ditolak di PowerShell | Jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, atau pakai Command Prompt |
| Bagian Sistem Pakar kosong | Pastikan `sistem_pakar.py` ada di folder `modul` |

## Tim

| Anggota | Peran |
|---|---|
| Sri Rezeki Marito Manalu | Data dan model Machine Learning |
| Bunga Lestari | Aplikasi dan uji efisiensi |
| Baktiar Lammartua Purba | Sistem Pakar dan landasan teori |
| Friska Fadilah Simatupang | Evaluasi, survei, dan dokumentasi |

## Sumber

Dataset: Kaggle, "Kesehatan Mental Mahasiswa Gen-Z Indonesia 2026" (Luthfi Muth'athohirin, 2026, lisensi CC0).

## Cara membaca hasil

- **Kelas risiko:** Rendah, Sedang, atau Tinggi. Ini gambaran awal, bukan diagnosis.
- **Peluang tiap kelas:** ditulis dengan kata dan angka dibulatkan. "Sangat mungkin" berarti peluang 70% atau lebih, "mungkin" 40% sampai di bawah 70%, "kecil kemungkinannya" 5% sampai di bawah 40%, dan "sangat kecil kemungkinannya" di bawah 5%.
- **Kasus batas:** muncul bila dua peluang teratas hampir sama (selisih kurang dari 10 poin), sehingga hasilnya tidak boleh dianggap pasti.
- **Faktor pendukung:** isian yang paling mendorong hasil. Ini pola dari data, bukan sebab-akibat.
- **Pembanding Sistem Pakar:** hasil aturan dari literatur beserta jejak aturan yang terpicu. Kedua hasil boleh berbeda.
