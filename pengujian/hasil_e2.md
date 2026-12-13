# Hasil Uji Efisiensi (E2)

## Lingkungan pengujian

| Item | Nilai |
|---|---|
| Tanggal | 2026-12-13 10:34 |
| Sistem operasi | Windows-11-10.0.26300-SP0 |
| Prosesor | Intel64 Family 6 Model 186 Stepping 3, GenuineIntel |
| Python | 3.12.10 |
| scikit-learn | 1.6.1 |
| Model | DecisionTreeClassifier |

## Waktu prediksi (milidetik)

| Pengukuran | Percobaan | Rata-rata | Median | Simpangan baku | Terkecil | Persentil 95 | Terbesar |
|---|---|---|---|---|---|---|---|
| Fungsi prediksi_risiko saja | 1000 | 4.1 | 3.6 | 2.5 | 2.8 | 7.1 | 63.3 |
| Klik tombol sampai hasil lengkap siap | 30 | 63.6 | 56.0 | 18.6 | 48.2 | 104.4 | 126.2 |

Pengukuran pertama (prediksi_risiko saja) memakai 1.000 masukan acak dalam rentang data latih, setelah 20 percobaan pemanasan. Pengukuran kedua menjalankan aplikasi lengkap (prediksi, faktor berpengaruh, dan Sistem Pakar) tanpa waktu penggambaran di browser.

## Jumlah langkah pengguna

| Cara memakai | Langkah |
|---|---|
| Isi manual (7 isian + 1 klik tombol) | 8 |
| Memakai Contoh cepat (1 pilihan + 1 klik tombol) | 2 |

## Perbandingan dengan target

| Kriteria | Target | Hasil | Status |
|---|---|---|---|
| Waktu prediksi rata-rata | kurang dari 1000 ms | 4.1 ms | Terpenuhi |
| Waktu klik sampai hasil siap (rata-rata) | kurang dari 1000 ms | 63.6 ms | Terpenuhi |
| Langkah pengguna (isi manual) | 10 langkah atau kurang | 8 | Terpenuhi |
