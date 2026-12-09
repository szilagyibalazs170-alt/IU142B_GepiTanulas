# Neurális tünetosztályozó – Streamlit + Docker

Kész webes felület a korábban tanított 256 → 128 neuronos hálóhoz.
377 választható tünet, 640 betegség, top 5 eredmény, modellpontszámok,
példabetöltés, törlés és a mentett teszteredmények bemutatása.
A modell része a csomagnak; nem kell újratanítani vagy datasetet letölteni.
Az angol címkék az eredeti adatokat követik, a kezelőfelület magyar.

## 1. Indítás Dockerrel

Csomagold ki a ZIP-et. Nyiss terminált a `neural_streamlit` mappában,
ahol a Dockerfile és a compose.yaml található. Működő Docker Engine és
Docker Compose szükséges; az első buildhez internetkapcsolat kell.

```bash
docker compose up --build -d
```

Nyisd meg: **http://localhost:8501**

```bash
docker compose logs -f web
docker compose down
```

Compose nélkül:

```bash
docker build -t neural-streamlit .
docker run --rm -p 127.0.0.1:8501:8501 neural-streamlit
```

Ez a konfiguráció a saját gépeden nyitja meg az alkalmazást, nem hoz létre
nyilvános internetes címet. A böngészőlap a Streamlit felület; külön HTML,
FastAPI vagy frontend szerver nem szükséges.

## 2. Megosztható weboldal saját Docker nélkül

A Streamlit Community Cloud közvetlenül a Python-alkalmazást futtatja,
nem a Dockerfile-t. A dockeres fájlok ettől még mellékelhetők a beadandóhoz.

1. Hozz létre egy GitHub-repositoryt a saját fiókodban.
2. Töltsd fel a kicsomagolt mappa tartalmát (ne csak a ZIP-et). A gyökérben
   legyen az app.py, predictor.py, model.joblib, training_results.json és
   requirements.txt. A `.streamlit/config.toml` a megjelenéshez szükséges.
   A modell kb. 3,2 MB. Publikáláskor ellenőrizd a dataset/modell megosztási feltételeit.
3. Nyisd meg a https://share.streamlit.io oldalt, jelentkezz be, és kapcsolódj a GitHub-fiókodhoz.
4. Válaszd a Create app lehetőséget, majd a saját repositorydat és branch-edet.
5. A belépési fájl: `app.py`. Ha a teljes mappát töltötted fel, akkor
   `neural_streamlit/app.py` legyen az elérési út.
6. Advanced settings: Python **3.12**. Ehhez a demóhoz nem kell API-kulcs vagy secret.
7. Indítsd a telepítést. Az elkészült app `streamlit.app` címet kap, amely megosztható.

Ez nem igényel Docker-telepítést a saját gépeden. A csomag nincs automatikusan
feltöltve a GitHub-fiókodba, és még nincs nyilvánosan publikálva.

## 3. Közvetlen helyi indítás Windows alatt

Python 3.12 szükséges. A mappában nyitott PowerShellből:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Nem szükséges aktiválni a környezetet vagy módosítani a PowerShell execution policy-t.
Nyisd meg: http://localhost:8501. Leállítás: Ctrl+C.

Linux/macOS:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## 4. Dockeres webes tárhely

Docker buildet támogató tárhelyen a repository gyökérkönyvtárából építsd a
Dockerfile-t, a szolgáltatás belső HTTP-portját pedig állítsd **8501**-re.
Health check: `/_stcore/health`. A szolgáltató HTTPS-címét használd, és
engedélyeznie kell a WebSocket kapcsolatot is. A konténer 0.0.0.0-n figyel.
A mellékelt Compose alapértelmezésben csak helyi elérést ad.
Ha a tárhely kötelezően más portot használ, az indítóparancsban a
`--server.port=8501` értéket a szolgáltató által elvárt portra kell módosítani.

## 5. Modell és értelmezés

A csomag a `neural_full640/network_256_128` modell változatlan másolatát használja.
151 426 tanító- és 37 856 teszteset; accuracy 83,79%, macro F1 77,64%.
A tünetvektor oszlopsorrendjét a mentett modellcsomag biztosítja.
A ki nem választott tünet 0 értéket kap, nem külön „ismeretlen” kategóriát.
A top 5 pontszám nem orvosilag validált betegségvalószínűség.
Oktatási demó, szintetikus adatokon; nem diagnosztikai eszköz.
Az alkalmazáskód nem menti fájlba a megadott tüneteket.

## 6. Ellenőrzés

```bash
python -m unittest -v test_app.py
```

Az automatikus teszt ellenőrzi a mentett modellhez viszonyított előrejelzéseket,
a bemenetellenőrzést és a Streamlit felület példabetöltését, kiértékelését,
törlését, illetve az elavult eredmények eltüntetését tünetváltáskor.
A Python/Streamlit tesztek futtatva. Docker daemon ebben a készítési
környezetben nincs, ezért tényleges Docker build nem történt.

Hivatalos útmutatók:
- https://docs.streamlit.io/deploy/tutorials/docker
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
