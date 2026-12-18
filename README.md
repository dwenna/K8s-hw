# Kubernetes házi feladat

A részletes dokumentáció képernyőképekkel a `Dokumentacio` fájlban található.

## Alkalmazás áttekintése

| Komponens | Szerep |
|---|---|
| **Nginx frontend** | Statikus HTML oldal, a `/api/*` és `/health` kéréseket a backendnek proxyzza. NodePort-on érhető el |
| **Python (Flask) backend** | JSON API és CPU-igényes számítás, `APP_MODE=server`, 2–5 replika |
| **Terhelésgenerátor** | Ugyanaz az image `APP_MODE=load-generator` módban |

Backend végpontok:

| Útvonal | Válasz |
|---|---|
| `/api/message` | JSON üzenet |
| `/api/info` | JSON: pod hostneve és verzió |
| `/health` | `ok` (probe-okhoz) |
| `/api/compute?seconds=N` | CPU-terhelés N másodpercig, legfeljebb 15 s |

Az `APP_MODE` környezeti változó (`server` | `load-generator`) választja ki, hogy az image melyik szerepben indul.

## Architektúra

Böngésző/curl → **Service nginx-frontend** (NodePort **30789** → 80) → **Nginx pod** → **Service python-backend** (ClusterIP **8080** → 5000) → **Python podok** (2–5)
A terhelésgenerátor a `python-backend:8080` Service-en át éri el a backendet. A HPA a backend Deploymentet skálázza.
