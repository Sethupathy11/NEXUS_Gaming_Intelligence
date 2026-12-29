from flask import Flask, render_template, request, jsonify
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json, hashlib, os
import joblib
import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors

app = Flask(__name__)
BASE = Path(__file__).resolve().parent
GAMES_FILE, GPUS_FILE = BASE/"games.csv", BASE/"gpus.csv"
MODEL_FILE = BASE/"nexus_model.pkl"
COVER_CACHE_FILE = BASE/"cover_cache.json"
MODEL_VERSION = 1

FPS_COLUMNS = {
    "Intel Iris Xe": "fps_1080p_high_iris_xe",
    "AMD Radeon 780M": "fps_1080p_high_radeon_780m",
    "NVIDIA GTX 1650": "fps_1080p_high_gtx_1650",
    "NVIDIA GTX 1660 SUPER": "fps_1080p_high_gtx_1660_super",
    "NVIDIA RTX 3060": "fps_1080p_high_rtx_3060",
    "AMD RX 7600": "fps_1080p_high_rx_7600",
    "NVIDIA RTX 4060": "fps_1080p_high_rtx_4060",
    "NVIDIA RTX 5060": "fps_1080p_high_rtx_5060",
    "NVIDIA RTX 4070": "fps_1080p_high_rtx_4070",
    "AMD RX 7800 XT": "fps_1080p_high_rx_7800_xt",
    "NVIDIA RTX 5070": "fps_1080p_high_rtx_5070",
    "NVIDIA RTX 4090": "fps_1080p_high_rtx_4090",
}
GPU_SCORES = {
    "Intel Iris Xe":2610, "AMD Radeon 780M":6866, "NVIDIA GTX 1650":7873,
    "NVIDIA GTX 1660 SUPER":12683, "NVIDIA RTX 3060":17008, "AMD RX 7600":16548,
    "NVIDIA RTX 4060":19530, "NVIDIA RTX 5060":20836, "NVIDIA RTX 4070":26918,
    "AMD RX 7800 XT":24322, "NVIDIA RTX 5070":28771, "NVIDIA RTX 4090":38081
}
FEATURES = ["min_gpu_g3d","rec_gpu_g3d","min_ram_gb","rec_ram_gb","release_year","gpu_score"]
db = {"games":None,"gpus":None,"model":None,"imputer":None,"mae":None,"error":None}
COVER_CACHE = {}
try:
    if COVER_CACHE_FILE.exists():
        COVER_CACHE = json.loads(COVER_CACHE_FILE.read_text(encoding="utf-8"))
except Exception:
    COVER_CACHE = {}

def dataset_fingerprint():
    """Detect dataset changes so an old fitted model is never reused for new CSV data."""
    digest = hashlib.sha256()
    for path in (GAMES_FILE, GPUS_FILE):
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
    return digest.hexdigest()

def save_model_bundle(bundle):
    """Write the trained estimator and preprocessing object to a local pickle file."""
    temp_file = MODEL_FILE.with_suffix(".pkl.tmp")
    joblib.dump(bundle, temp_file, compress=3)
    os.replace(temp_file, MODEL_FILE)

def persist_cover_cache():
    try:
        temp_file = COVER_CACHE_FILE.with_suffix(".json.tmp")
        temp_file.write_text(json.dumps(COVER_CACHE, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp_file, COVER_CACHE_FILE)
    except Exception:
        pass


def get_game_cover(name):
    """Find a Steam library cover for a title; cache both hits and misses."""
    key = str(name).strip().lower()
    if key in COVER_CACHE:
        return COVER_CACHE[key]
    cover = ""
    try:
        url = "https://store.steampowered.com/api/storesearch/?" + urlencode({
            "term": str(name), "l": "english", "cc": "US"
        })
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 NEXUS-Gaming-Intelligence"})
        with urlopen(req, timeout=1.5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        items = payload.get("items") or []
        if items:
            app_id = items[0].get("id")
            if app_id:
                cover = f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{app_id}/header.jpg"
    except Exception:
        pass
    COVER_CACHE[key] = cover
    persist_cover_cache()
    return cover

def initialize():
    if not GAMES_FILE.exists() or not GPUS_FILE.exists():
        raise FileNotFoundError("games.csv and gpus.csv must be in the same folder as app.py.")
    games, gpus = pd.read_csv(GAMES_FILE), pd.read_csv(GPUS_FILE)
    games.columns = games.columns.str.strip()
    gpus.columns = gpus.columns.str.strip()
    required = {"name","min_gpu_g3d","rec_gpu_g3d","min_ram_gb","rec_ram_gb","release_year"}
    missing = required - set(games.columns)
    if missing: raise ValueError("games.csv missing columns: " + ", ".join(sorted(missing)))
    if not {"name","g3d_mark"}.issubset(gpus.columns):
        raise ValueError("gpus.csv must contain name and g3d_mark columns.")
    for col in FEATURES[:-1]:
        games[col] = pd.to_numeric(games[col], errors="coerce")
    for col in FPS_COLUMNS.values():
        if col in games: games[col] = pd.to_numeric(games[col], errors="coerce")
    gpus["g3d_mark"] = pd.to_numeric(gpus["g3d_mark"], errors="coerce")
    samples=[]
    for gpu, col in FPS_COLUMNS.items():
        if col not in games: continue
        part=games[["min_gpu_g3d","rec_gpu_g3d","min_ram_gb","rec_ram_gb","release_year",col]].copy()
        part["gpu_score"]=GPU_SCORES[gpu]
        part=part.rename(columns={col:"fps"})
        samples.append(part[FEATURES+["fps"]])
    data=pd.concat(samples,ignore_index=True).replace([np.inf,-np.inf],np.nan).dropna(subset=["fps"])
    if len(data)<20: raise ValueError("Not enough benchmark rows in games.csv.")
    X,y=data[FEATURES],data["fps"].clip(0,500)
    fingerprint = dataset_fingerprint()
    if MODEL_FILE.exists():
        try:
            bundle = joblib.load(MODEL_FILE)
            if (bundle.get("model_version") == MODEL_VERSION
                    and bundle.get("dataset_fingerprint") == fingerprint
                    and bundle.get("features") == FEATURES):
                db.update(games=games, gpus=gpus, model=bundle["model"],
                          imputer=bundle["imputer"], mae=float(bundle["mae"]), error=None)
                print(f"Loaded saved NEXUS model: {MODEL_FILE.name}")
                return
        except Exception as exc:
            print("Saved model could not be loaded; retraining:", exc)

    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42)
    imputer=SimpleImputer(strategy="median")
    Xtr=imputer.fit_transform(Xtr); Xte=imputer.transform(Xte)
    model=RandomForestRegressor(n_estimators=180,min_samples_leaf=2,max_features=.9,n_jobs=-1,random_state=42)
    model.fit(Xtr,ytr)
    mae=float(mean_absolute_error(yte,model.predict(Xte)))
    bundle = {"model_version": MODEL_VERSION, "dataset_fingerprint": fingerprint,
              "features": FEATURES, "model": model, "imputer": imputer, "mae": mae}
    save_model_bundle(bundle)
    db.update(games=games,gpus=gpus,model=model,imputer=imputer,mae=mae,error=None)
    print(f"Trained and saved NEXUS model: {MODEL_FILE.name}")

def gpu_score(gpu):
    if gpu in GPU_SCORES: return GPU_SCORES[gpu]
    g=db["gpus"]
    match=g[g["name"].astype(str).str.lower()==gpu.lower()]
    if match.empty: match=g[g["name"].astype(str).str.contains(gpu,case=False,na=False)]
    if match.empty or pd.isna(match.iloc[0]["g3d_mark"]):
        raise ValueError("GPU benchmark score not found. Choose a listed GPU profile.")
    return float(match.iloc[0]["g3d_mark"])

def predict_row(row,gpu,ram):
    score=gpu_score(gpu)
    x=pd.DataFrame([{
        "min_gpu_g3d":row.get("min_gpu_g3d"),"rec_gpu_g3d":row.get("rec_gpu_g3d"),
        "min_ram_gb":row.get("min_ram_gb"),"rec_ram_gb":row.get("rec_ram_gb"),
        "release_year":row.get("release_year"),"gpu_score":score
    }])[FEATURES]
    x["min_ram_gb"]=x["min_ram_gb"].fillna(4)
    x["rec_ram_gb"]=x["rec_ram_gb"].fillna(x["min_ram_gb"])
    fps=float(db["model"].predict(db["imputer"].transform(x))[0])
    rec_ram=pd.to_numeric(pd.Series([row.get("rec_ram_gb")]),errors="coerce").iloc[0]
    if pd.notna(rec_ram) and ram<float(rec_ram): fps*=max(.55,ram/max(float(rec_ram),1))
    return max(1,round(fps))

@app.get("/")
def index(): return render_template("index.html")

@app.get("/api/status")
def status():
    if db["games"] is None:
        return jsonify(loaded=False,error=db["error"] or "Dataset files could not be loaded.")
    return jsonify(loaded=True,games=len(db["games"]),gpus=len(db["gpus"]),mae=round(db["mae"],1),saved_model=MODEL_FILE.exists())

@app.get("/api/options")
def options():
    if db["games"] is None: return jsonify(games=[],gpus=[])
    names=db["games"]["name"].dropna().astype(str).drop_duplicates().sort_values().tolist()
    # offer supported measured GPU profiles first, plus common dataset GPU names
    all_gpus=list(dict.fromkeys(list(FPS_COLUMNS.keys())+db["gpus"]["name"].dropna().astype(str).tolist()))
    return jsonify(games=names,gpus=all_gpus)

@app.post("/api/predict")
def predict():
    try:
        if db["games"] is None: raise ValueError("Dataset did not load. Keep both CSV files beside app.py.")
        d=request.get_json(); title=d.get("game","").strip(); gpu=d.get("gpu",""); ram=int(d.get("ram",16))
        hit=db["games"][db["games"]["name"].astype(str).str.lower()==title.lower()]
        if hit.empty: hit=db["games"][db["games"]["name"].astype(str).str.contains(title,case=False,na=False)].head(1)
        if hit.empty: raise ValueError("Game not found. Try another title.")
        row=hit.iloc[0]; fps=predict_row(row,gpu,ram)
        return jsonify(game=str(row["name"]),fps=fps,gpu=gpu,cpu=str(d.get("cpu", "")),mae=round(db["mae"],1),
                       performance="Excellent" if fps>=100 else "Smooth" if fps>=60 else "Playable" if fps>=30 else "Low")
    except Exception as e: return jsonify(error=str(e)),400

@app.post("/api/recommend")
def recommend():
    try:
        if db["games"] is None: raise ValueError("Dataset did not load.")
        d=request.get_json() or {}; gpu=str(d.get("gpu", "")).strip(); ram=int(d.get("ram",16))
        if not gpu: raise ValueError("Select a GPU first.")
        score=gpu_score(gpu)
        games=db["games"].copy()
        X=games[["min_gpu_g3d","rec_gpu_g3d","min_ram_gb","rec_ram_gb","release_year"]].copy()
        X["gpu_score"]=score
        X["min_ram_gb"]=pd.to_numeric(X["min_ram_gb"],errors="coerce").fillna(4)
        X["rec_ram_gb"]=pd.to_numeric(X["rec_ram_gb"],errors="coerce").fillna(X["min_ram_gb"])
        for col in FEATURES: X[col]=pd.to_numeric(X[col],errors="coerce")
        predictions=db["model"].predict(db["imputer"].transform(X[FEATURES]))
        # Keep RAM impact consistent with the FPS predictor.
        rec_ram=pd.to_numeric(games["rec_ram_gb"],errors="coerce").fillna(pd.to_numeric(games["min_ram_gb"],errors="coerce").fillna(4)).to_numpy()
        ram_factor=np.where(rec_ram>ram,np.maximum(.55,ram/np.maximum(rec_ram,1)),1.0)
        fps_values=np.maximum(1,np.rint(np.clip(predictions,0,500)*ram_factor)).astype(int)
        games["_fps"]=fps_values
        games=games.sort_values("_fps",ascending=False).head(40)
        selected_cpu=str(d.get("cpu", "")).strip().lower()
        result=[]
        for _,r in games.iterrows():
            yr=r.get("release_year"); mr=r.get("min_ram_gb"); app_id=r.get("steam_appid")
            rec_cpu=str(r.get("rec_cpu", "") or "")
            result.append({"name":str(r["name"]),"fps":int(r["_fps"]),
                           "year":None if pd.isna(yr) else int(yr),
                           "min_ram":None if pd.isna(mr) else float(mr),
                           "cpu_requirement":rec_cpu,
                           "cpu_match":bool(selected_cpu and selected_cpu in rec_cpu.lower()),
                           "image_url":(f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{int(app_id)}/header.jpg" if pd.notna(app_id) else "")})
        return jsonify(items=result)
    except Exception as e: return jsonify(error=str(e)),400

@app.post("/api/similar")
def similar():
    try:
        if db["games"] is None: raise ValueError("Dataset did not load.")
        title=request.get_json().get("game","").strip(); games=db["games"]
        hit=games[games["name"].astype(str).str.lower()==title.lower()]
        if hit.empty: hit=games[games["name"].astype(str).str.contains(title,case=False,na=False)].head(1)
        if hit.empty: raise ValueError("Game not found.")
        cols=["min_gpu_g3d","rec_gpu_g3d","min_ram_gb","rec_ram_gb","release_year"]
        matrix=games[cols].apply(pd.to_numeric,errors="coerce")
        matrix=matrix.fillna(matrix.median()).fillna(0)
        scaler=StandardScaler(); scaled=scaler.fit_transform(matrix)
        count=min(8,len(games))
        model=NearestNeighbors(n_neighbors=count).fit(scaled)
        distances,indices=model.kneighbors([scaled[hit.index[0]]])
        out=[]
        for dist,idx in zip(distances[0][1:],indices[0][1:]):
            game_name = str(games.iloc[idx]["name"])
            out.append({"name":game_name,"similarity":round(100/(1+float(dist)),1),
                        "image_url":get_game_cover(game_name)})
        return jsonify(items=out)
    except Exception as e: return jsonify(error=str(e)),400

if __name__=="__main__":
    try:
        initialize()
        print(f"NEXUS dataset auto-loaded: {len(db['games']):,} games | {len(db['gpus']):,} GPUs")
    except Exception as e:
        db["error"]=str(e)
        print("DATASET ERROR:",e)
    print("\\nNEXUS GAMING AI -> http://127.0.0.1:5000\\n")
    app.run(debug=False)
