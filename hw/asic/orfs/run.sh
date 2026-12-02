#!/usr/bin/env bash
# X89 runner: hw/asic/orfs/run.sh <variant> <work dir> [config.mk name, default config.mk; X105: config_core.mk]
set -u
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
V="$1"; W="$2"; mkdir -p "$W"
docker run --rm -u "$(id -u):$(id -g)" -v "$REPO":/work:ro -v "$W":/out openroad/orfs:latest bash -lc \
  "source /OpenROAD-flow-scripts/env.sh >/dev/null 2>&1; cd /OpenROAD-flow-scripts/flow && \
   make WORK_HOME=/out FLOW_VARIANT=$V NUM_CORES=${NUM_CORES:-6} DESIGN_CONFIG=/work/hw/asic/orfs/${3:-config.mk}"
