# webapp Helm chart

A kétrétegű alkalmazás (Nginx frontend + Python backend + terhelésgenerátor) összes Kubernetes-erőforrását tartalmazza.

## Tartalom

| Sablon | Erőforrás |
|---|---|
| `python-deployment.yaml` | backend Deployment |
| `python-service.yaml` | backend Service (ClusterIP) |
| `python-hpa.yaml` | HorizontalPodAutoscaler (2–5 replika) |
| `nginx-deployment.yaml` | Nginx Deployment |
| `nginx-service.yaml` | Nginx Service (NodePort) |
| `nginx-configmap.yaml` | Nginx konfiguráció és HTML (`files/index.html`, `.Files.Get`) |
| `load-generator-deployment.yaml` | terhelésgenerátor Deployment |
| `load-generator-configmap.yaml` | generátor paraméterei |

A névteret a sablonok a `.Release.Namespace`-ből veszik; a namespace-t **nem** a chart hozza létre, hanem a `--create-namespace` kapcsoló.

A Deploymentek `checksum/config` annotációt kapnak a ConfigMap tartalmának hash-éből, így ConfigMap-változás Helm upgrade-nél automatikusan új podokat eredményez.

## Beállítások (`values.yaml`)

Az összes állítható érték a `values.yaml`-ban van (image repository és tag, replikaszám, portok, erőforrások, HPA határok és célérték, generátor paraméterei). A sablonokban nincs keménykódolt beállítás. Gyakran módosított értékek:

| Érték | Jelentés |
|---|---|
| python image `repository` / `tag` | `dwenna/python-homework` / `1.0` |
| `loadGenerator.config.requestInterval` | kérés-körök közti idő (mp) |
| `loadGenerator.config.computeDuration` | egy kérés számítási ideje (mp) |
| `loadGenerator.config.concurrentRequests` | párhuzamos kérések |

(A pontos kulcsnevek a `values.yaml`-ban találhatók.)

## Használat

A repo gyökeréből:

```bash
./deploy.sh        # telepít, ha a release nem létezik, egyébként frissít
```

Ez a következőt futtatja:

```bash
helm upgrade --install webapp ./helm/webapp \
  --namespace bd7m4o --create-namespace --wait --timeout 3m
```

### Ellenőrzés

```bash
helm lint ./helm/webapp
helm template webapp ./helm/webapp --namespace bd7m4o
helm list -n bd7m4o
helm status webapp -n bd7m4o
helm get values webapp -n bd7m4o -a
```

### Frissítés

Módosítsd az értéket a `values.yaml`-ban (például `requestInterval`), majd futtasd újra a `./deploy.sh`-t. A változás a ConfigMapen és a `checksum/config` annotáción keresztül jut el a futó podokhoz.

### Eltávolítás

```bash
helm uninstall webapp -n bd7m4o
```

Törlődik minden, amit a release létrehozott (Deploymentek, Service-ek, ConfigMapek, HPA). A névtér megmarad, mert nem a release hozta létre. A `./deploy.sh` utána újra telepíti az alkalmazást.

## Megjegyzés

A közös fürt CPU-kapacitása korlátozott lehet; ilyenkor egyes podok `Pending` állapotban maradnak, és a `--wait` időtúllépéssel jelezhet hibát. Ez nem a chart hibája.
