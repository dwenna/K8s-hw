#!/usr/bin/env bash
set -euo pipefail

RELEASE="${RELEASE:-webapp}"
NAMESPACE="${NAMESPACE:-bd7m4o}"
CHART="$(cd "$(dirname "$0")" && pwd)/helm/webapp"

if ! command -v helm >/dev/null 2>&1; then
  echo "ERROR: helm is not installed. See https://helm.sh/docs/intro/install/" >&2
  exit 1
fi

if helm status "$RELEASE" --namespace "$NAMESPACE" >/dev/null 2>&1; then
  echo "Release '$RELEASE' exists in '$NAMESPACE': upgrading..."
else
  echo "Release '$RELEASE' not found in '$NAMESPACE': installing..."
fi

helm upgrade --install "$RELEASE" "$CHART" \
  --namespace "$NAMESPACE" \
  --create-namespace \
  --wait --timeout 3m

echo
helm status "$RELEASE" --namespace "$NAMESPACE"