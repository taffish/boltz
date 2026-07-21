ARG PYTHON_IMAGE=python:3.11.13-slim-bookworm

FROM ${PYTHON_IMAGE} AS builder

ARG TARGETARCH
ARG BOLTZ_VERSION=2.2.1
ARG BOLTZ_SOURCE_SHA256=dfbc5847a9d378a1e24829ff53c3faa182fb945775074712c130a3884710736d
ARG BOLTZ_SOURCE_URL=https://github.com/jwohlwend/boltz/archive/refs/tags/v2.2.1.tar.gz
ARG NUMPY_VERSION=1.26.4
ARG PANDAS_VERSION=3.0.3
ARG RDKIT_VERSION=2026.3.4
ARG TYPES_REQUESTS_VERSION=2.33.0.20260712

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_INDEX_URL=https://pypi.org/simple

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        curl; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    mkdir -p /opt/boltz/source /opt/boltz/share /usr/local/libexec; \
    curl -fL --retry 8 --retry-delay 5 --connect-timeout 30 \
        "${BOLTZ_SOURCE_URL}" -o /tmp/boltz-source.tar.gz; \
    echo "${BOLTZ_SOURCE_SHA256}  /tmp/boltz-source.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/boltz-source.tar.gz -C /opt/boltz/source --strip-components=1; \
    test "$(python -c 'import tomllib; print(tomllib.load(open("/opt/boltz/source/pyproject.toml", "rb"))["project"]["version"])')" = "${BOLTZ_VERSION}"; \
    rm -f /tmp/boltz-source.tar.gz

RUN set -eux; \
    python -m pip install --upgrade \
        "pip==26.1.2" \
        "setuptools==83.0.0" \
        "wheel==0.47.0" \
        "packaging==26.2"; \
    python -m pip install --prefer-binary \
        "torch==2.7.1" \
        "numpy==${NUMPY_VERSION}" \
        "pandas==${PANDAS_VERSION}" \
        "rdkit==${RDKIT_VERSION}" \
        "types-requests==${TYPES_REQUESTS_VERSION}"; \
    python -m pip install --prefer-binary /opt/boltz/source; \
    if [ "${TARGETARCH}" = "amd64" ]; then \
        python -m pip install --prefer-binary \
            "cuequivariance-ops-cu12==0.8.0" \
            "cuequivariance-ops-torch-cu12==0.8.0" \
            "cuequivariance-torch==0.8.0"; \
    fi; \
    python -m pip check; \
    mv /usr/local/bin/boltz /usr/local/libexec/boltz-upstream; \
    chmod 0755 /usr/local/libexec/boltz-upstream; \
    python -m pip freeze | LC_ALL=C sort > /opt/boltz/share/python-packages.txt; \
    cp /opt/boltz/source/LICENSE /opt/boltz/share/UPSTREAM-LICENSE; \
    rm -rf \
        /opt/boltz/source/.github \
        /opt/boltz/source/tests \
        /root/.cache \
        /tmp/* \
        /usr/local/lib/python3.11/site-packages/torch/include \
        /usr/local/lib/python3.11/site-packages/torch/share/cmake; \
    find /opt/boltz/source /usr/local/lib/python3.11/site-packages \
        -type d -name '__pycache__' -prune -exec rm -rf '{}' +; \
    find /opt/boltz/source /usr/local/lib/python3.11/site-packages \
        -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

FROM ${PYTHON_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    BOLTZ_CACHE=/opt/boltz-cache \
    MPLCONFIGDIR=/tmp/matplotlib \
    NUMBA_CACHE_DIR=/tmp/numba \
    XDG_CACHE_HOME=/tmp/xdg-cache \
    XDG_CONFIG_HOME=/tmp/xdg-config \
    XDG_DATA_HOME=/tmp/xdg-data

COPY --from=builder /usr/local /usr/local
COPY --from=builder /opt/boltz /opt/boltz
COPY LICENSE /opt/boltz/share/TAFFISH-LICENSE
COPY docker/boltz-assets.py /usr/local/libexec/boltz-assets.py
COPY docker/boltz-entrypoint.py /usr/local/bin/boltz
COPY docker/testdata /opt/boltz/share/testdata

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        libexpat1 \
        libgomp1 \
        libx11-6 \
        libxext6 \
        libxrender1; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*; \
    mkdir -p /opt/boltz-cache; \
    chmod 0755 \
        /usr/local/bin/boltz \
        /usr/local/libexec/boltz-assets.py \
        /usr/local/libexec/boltz-upstream; \
    ln -s /usr/local/libexec/boltz-assets.py /usr/local/bin/boltz-download-assets; \
    ln -s /usr/local/libexec/boltz-assets.py /usr/local/bin/boltz-check-assets; \
    ln -s /usr/local/libexec/boltz-upstream /usr/local/bin/boltz-upstream; \
    dpkg-query -W -f='${Package}\t${Version}\n' | LC_ALL=C sort \
        > /opt/boltz/share/system-packages.tsv

RUN set -eux; \
    python -c 'import importlib.metadata as md; assert md.version("boltz") == "2.2.1"'; \
    boltz --help 2>&1 | grep -F "predict" >/dev/null; \
    boltz predict --help > /tmp/boltz-predict-help.txt; \
    grep -F -- "--accelerator" /tmp/boltz-predict-help.txt >/dev/null; \
    grep -F -- "--use_msa_server" /tmp/boltz-predict-help.txt >/dev/null; \
    grep -F -- "--no_kernels" /tmp/boltz-predict-help.txt >/dev/null; \
    boltz-download-assets --help 2>&1 | grep -F "Download pinned Boltz model and CCD assets" >/dev/null; \
    boltz-check-assets --help 2>&1 | grep -F "Validate a Boltz model and CCD cache" >/dev/null; \
    boltz-download-assets --dry-run 2>&1 | grep -F "boltz2_conf.ckpt" >/dev/null; \
    boltz-download-assets --list-models 2>&1 | grep -F "boltz1" >/dev/null; \
    tmp="$(mktemp -d)"; \
    if BOLTZ_CACHE="$tmp" boltz-check-assets --quick >"$tmp/check.log" 2>&1; then \
        cat "$tmp/check.log" >&2; exit 1; \
    fi; \
    grep -F "Boltz asset cache is incomplete or invalid" "$tmp/check.log" >/dev/null; \
    if BOLTZ_CACHE="$tmp" boltz predict /opt/boltz/share/testdata/tiny.yaml \
        >"$tmp/predict.log" 2>&1; then \
        cat "$tmp/predict.log" >&2; exit 1; \
    fi; \
    grep -F "refusing an implicit network download" "$tmp/predict.log" >/dev/null; \
    rm -rf "$tmp"; \
    python -c 'from pathlib import Path; from boltz.main import check_inputs; paths = check_inputs(Path("/opt/boltz/share/testdata/tiny.yaml")); assert paths == [Path("/opt/boltz/share/testdata/tiny.yaml")]'; \
    python -c 'import importlib.metadata as md; import torch, numpy, pandas, scipy, numba, gemmi, rdkit, Bio, pytorch_lightning; from rdkit import Chem; from rdkit.Chem.Draw import rdMolDraw2D; from boltz.model.layers.triangular_mult import TriangleMultiplicationOutgoing; drawer = rdMolDraw2D.MolDraw2DSVG(100, 100); drawer.DrawMolecule(Chem.MolFromSmiles("CCO")); drawer.FinishDrawing(); assert "<svg" in drawer.GetDrawingText(); layer = TriangleMultiplicationOutgoing(8); out = layer(torch.zeros(1, 3, 3, 8), torch.ones(1, 3, 3), use_kernels=False); assert out.shape == (1, 3, 3, 8); assert md.version("boltz") == "2.2.1"; assert torch.__version__.startswith("2.7.1")'; \
    if [ "$(dpkg --print-architecture)" = "amd64" ]; then \
        python -c 'import importlib.metadata as md; assert md.version("cuequivariance-torch") == "0.8.0"; assert md.version("cuequivariance-ops-torch-cu12") == "0.8.0"; dist = md.distribution("cuequivariance-ops-cu12"); assert dist.version == "0.8.0"; assert any(str(path).endswith("cuequivariance_ops/lib/libcue_ops.so") for path in dist.files)'; \
    else \
        python -c 'import platform; assert platform.machine().lower() in {"aarch64", "arm64"}'; \
    fi; \
    rm -rf /root/.cache /tmp/boltz-predict-help.txt /tmp/taf-boltz-* /tmp/matplotlib /tmp/numba /tmp/xdg-cache /tmp/xdg-config /tmp/xdg-data

ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=boltz

WORKDIR /workspace

LABEL org.opencontainers.image.title="TAFFISH Boltz" \
      org.opencontainers.image.description="Boltz 2.2.1 biomolecular structure and affinity prediction runtime" \
      org.opencontainers.image.source="https://github.com/taffish/boltz" \
      org.opencontainers.image.licenses="Apache-2.0"
