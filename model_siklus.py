from pathlib import Path
import joblib
import pandas as pd

_DIR = Path(__file__).parent
_CACHE = {}


def _load(k):
    if k not in _CACHE:
        _CACHE[k] = joblib.load(_DIR / f"model_hari{k}.joblib")
    return _CACHE[k]


def _status(p):
    return "Untung" if p > 0.5 else ("Rugi" if p < -0.5 else "Impas")


def predict_cycle(total_ayam_kg, harga_beli_per_kg, harga_jual_per_kg,
                  penjualan_kg, hari_mulai=0):
    k = 0
    for x in penjualan_kg:
        if x is None:
            break
        k += 1
    if k == 0 or any(x is not None for x in penjualan_kg[k:]):
        raise ValueError("Isi penjualan berurutan mulai dari hari 1.")

    p = [float(x) for x in penjualan_kg[:k]]
    total = float(total_ayam_kg)

    f = {
        "total_ayam_awal_kg": total,
        "harga_beli_per_kg": float(harga_beli_per_kg),
        "harga_jual_per_kg": float(harga_jual_per_kg),
        "hari_mulai": int(hari_mulai),
        "margin": float(harga_jual_per_kg) / float(harga_beli_per_kg),
        f"kum_h{k}": sum(p),
        f"kum_porsi_h{k}": sum(p) / total,
        f"sisa_est_h{k}": total - sum(p),
    }
    for i, x in enumerate(p, start=1):
        f[f"penjualan_hari{i}_kg"] = x
        f[f"porsi_h{i}"] = x / total

    bundle = _load(k)
    X = pd.DataFrame([f])[bundle["kolom"]]
    pct = float(bundle["model"].predict(X)[0])

    biaya = total * float(harga_beli_per_kg)
    return {
        "profit_pct": pct,
        "status": _status(pct),
        "hari_terisi": k,
        "profit_rp": pct / 100 * biaya,
        "model": bundle["nama"],
    }