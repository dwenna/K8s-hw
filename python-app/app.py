import logging
import os
import socket
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from flask import Flask, jsonify, request

VERSION = os.environ.get("APP_VERSION", "2.0")
MAX_SECONDS = 15

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("app")

app = Flask(__name__)


@app.route("/api/message")
def message():
    return jsonify(message="Hello from Python after change (8.2)!", application="Kubernetes homework")


@app.route("/api/info")
def info():
    # In a pod, the hostname is the pod name, so this shows which replica answered.
    return jsonify(hostname=socket.gethostname(), version=VERSION)


@app.route("/health")
def health():
    return jsonify(status="ok"), 200


def count_primes_for(seconds):
    "Burn CPU by testing numbers for primality until the time is up."
    deadline = time.monotonic() + seconds
    n, found = 2, 0
    while time.monotonic() < deadline:
        is_prime = True
        i = 2
        while i * i <= n:
            if n % i == 0:
                is_prime = False
                break
            i += 1
        if is_prime:
            found += 1
        n += 1
    return found


@app.route("/api/compute")
def compute():
    try:
        seconds = float(request.args.get("seconds", 5))
    except ValueError:
        return jsonify(error="seconds must be a number"), 400
    seconds = max(0.0, min(seconds, MAX_SECONDS))   # hard cap at 15 s
    start = time.monotonic()
    result = count_primes_for(seconds)
    return jsonify(
        hostname=socket.gethostname(),
        execution_time=round(time.monotonic() - start, 2),
        calculation="prime numbers",
        result=result,
    )


def run_server():
    # threaded=True lets /health answer while a /api/compute is running
    app.run(host="0.0.0.0", port=5000, threaded=True)


def run_load_generator():
    # All parameters come from the environment (filled from the ConfigMap).
    backend = os.environ["BACKEND_URL"].rstrip("/")
    interval = float(os.environ.get("REQUEST_INTERVAL", "1"))
    duration = float(os.environ.get("COMPUTE_DURATION", "5"))
    workers = int(os.environ.get("CONCURRENT_REQUESTS", "3"))
    log.info("load generator: url=%s interval=%s duration=%s concurrency=%s",
             backend, interval, duration, workers)

    def one_request(n):
        try:
            # No requests.Session on purpose: a new connection per call lets the
            # Service spread requests over all backend pods.
            r = requests.get(f"{backend}/api/compute",
                             params={"seconds": duration}, timeout=duration + 10)
            body = r.json()
            log.info("req %s -> %s from %s in %ss", n, r.status_code,
                     body.get("hostname"), body.get("execution_time"))
        except Exception as exc:          # log and keep going
            log.error("req %s failed: %s", n, exc)

    batch = 0
    while True:
        batch += 1
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for n in range(workers):
                pool.submit(one_request, f"{batch}.{n}")
        # leaving the 'with' block waits for the whole batch to finish
        time.sleep(interval)


if __name__ == "__main__":
    mode = os.environ.get("APP_MODE", "server")
    if mode == "server":
        run_server()
    elif mode == "load-generator":
        run_load_generator()
    else:
        raise SystemExit(f"Unknown APP_MODE: {mode}")