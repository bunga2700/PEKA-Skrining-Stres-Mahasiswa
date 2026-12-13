import json
from pathlib import Path

import joblib
import pandas as pd

FOLDER = Path(__file__).parent.parent
AMBANG_KASUS_BATAS = 0.10


def muat_model(path=FOLDER / "model" / "model.pkl"):
    return joblib.load(path)


def muat_konfigurasi(path=FOLDER / "data" / "konfigurasi.json"):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def prediksi_risiko(model, masukan):
    fitur = muat_konfigurasi()["fitur_skenario_a"]
    kurang = [nama for nama in fitur if nama not in masukan]
    if kurang:
        raise ValueError(f"Masukan belum lengkap, kurang: {kurang}")

    data = pd.DataFrame([{nama: masukan[nama] for nama in fitur}])
    peluang = model.predict_proba(data)[0]
    kelas = list(model.classes_)

    urutan = sorted(zip(kelas, peluang), key=lambda pasangan: pasangan[1], reverse=True)
    selisih = urutan[0][1] - urutan[1][1]

    return {
        "kelas": urutan[0][0],
        "probabilitas": {nama: float(nilai) for nama, nilai in zip(kelas, peluang)},
        "kasus_batas": bool(selisih < AMBANG_KASUS_BATAS),
    }
