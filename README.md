# Boltz

Boltz predicts molecular structures and estimates binding affinities between proteins and small molecules.

Boltz is developed by the [Boltz project](https://github.com/jwohlwend/boltz). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `boltz` · `2.2.1-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/boltz/2.2.1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/boltz) and [GHCR](https://github.com/taffish/boltz/pkgs/container/boltz).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**Boltz 2.2.1** includes the Boltz-1 and Boltz-2 software. Select a command after the TAFFISH launcher.

- `boltz` checks the model cache before prediction. `boltz-upstream` bypasses this check and can trigger automatic downloads.
- `boltz-download-assets` fetches the separate model and chemical data files. `boltz-check-assets` checks the local cache.

The arm64 build is CPU-only. The amd64 build supports NVIDIA GPUs. The optional MSA server sends queries to a remote service.

The bundled training, data and benchmark scripts are source references. They require separate data and tools such as MMseqs2, OpenStructure or nested Docker.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install boltz 2.2.1-r1
```

## Quick Start

Use the asset helper to preview the default download plan. No model cache or prediction input is required.

```sh
taf-boltz-v2.2.1-r1 boltz-download-assets --dry-run
```

Review the plan in the terminal. This dry run does not download model assets.

## Usage

Show TAFFISH and upstream help:

```sh
taf-boltz --help
taf-boltz -- --help
taf-boltz boltz predict --help
```

Prepare the default Boltz-2 cache before the first prediction:

```sh
mkdir -p "$HOME/.local/share/taffish/models/boltz/2.2.1"
cd "$HOME/.local/share/taffish/models/boltz/2.2.1"
taf-boltz boltz-download-assets
taf-boltz boltz-check-assets
```

Run a no-MSA prediction from a YAML file:

```sh
taf-boltz boltz predict input.yaml \
  --out_dir boltz-out \
  --accelerator gpu
```

CPU inference is much slower and must use the non-CUDA kernels. The TAFFISH
guard adds `--no_kernels` automatically when `--accelerator cpu` is selected:

```sh
taf-boltz boltz predict input.yaml \
  --out_dir boltz-out \
  --accelerator cpu
```

On native `linux/arm64`, the wrapper also selects CPU inference automatically
when no accelerator is specified. Apple GPU acceleration is not exposed through
the Linux container.

### Command Mode

TAFFISH automatic command mode treats the first non-option argument as an
executable inside the image. `predict` is an upstream subcommand, not a separate
executable, so use the explicit command form:

```sh
taf-boltz boltz predict input.yaml ...
```

Do not use `taf-boltz predict ...`; TAFFISH would look for an executable named
`predict`. Use `taf-boltz -- --help` for option-leading arguments to the default
`boltz` command. Packaged helpers are executable command-mode targets:

```sh
taf-boltz boltz-download-assets --help
taf-boltz boltz-check-assets --help
taf-boltz python --version
taf-boltz python analysis.py
```

<details>
<summary>Preparing Model Assets</summary>

No model or CCD asset is embedded in the image. The default Boltz-2 set is:

| Asset | Size | Purpose |
| --- | ---: | --- |
| `mols.tar` plus extracted `mols/` | 1.86 GB archive | Boltz-2 chemical components |
| `boltz2_conf.ckpt` | 2.29 GB | structure/confidence model |
| `boltz2_aff.ckpt` | 2.06 GB | affinity model |

The downloaded files total about 6.20 GB, and extraction requires additional
disk space. All three are required by upstream's Boltz-2 startup path even for
a structure-only run. Assets are pinned to Hugging Face repository commit
`6fdef46d763fee7fbb83ca5501ccceff43b85607` and verified by exact size and
SHA256.

Inspect the plan without downloading:

```sh
taf-boltz boltz-download-assets --dry-run
taf-boltz boltz-download-assets --list-models
```

Perform full validation or a faster repeated size-only check:

```sh
taf-boltz boltz-check-assets
taf-boltz boltz-check-assets --quick
taf-boltz boltz-check-assets --load-checkpoint
```

The download helper writes to the current directory unless `--data-root` is
given. The check helper defaults to the mounted `BOLTZ_CACHE`, so cache
auto-discovery and `TAFFISH_BOLTZ_DATA_PATH` work without another path option.

`--load-checkpoint` is a heavier integrity check that deserializes each selected
checkpoint on CPU. Interrupted downloads resume from `.part` files. Invalid
existing files are not overwritten unless `--force` is explicitly supplied.

#### Boltz-1 assets

The optional Boltz-1 set contains `ccd.pkl` (346 MB) and
`boltz1_conf.ckpt` (3.60 GB). Prepare and select it explicitly:

```sh
cd "$HOME/.local/share/taffish/models/boltz/2.2.1"
taf-boltz boltz-download-assets --model boltz1
taf-boltz boltz-check-assets --model boltz1

taf-boltz boltz predict input.yaml \
  --model boltz1 \
  --out_dir boltz1-out
```

Use `--model all` to prepare or validate both complete sets in one cache.
Boltz-1 assets are pinned to repository commit
`7c1d83b779e4c65ecc37dfdf0c6b2788076f31e1`.

#### Cache discovery

The wrapper searches these paths in order when no explicit path is set:

```text
$HOME/.local/share/taffish/models/boltz/2.2.1
$HOME/.cache/taffish/boltz/2.2.1
/usr/local/share/taffish/models/boltz/2.2.1
/opt/taffish/models/boltz/2.2.1
```

Select a personal, shared, or site cache explicitly:

```sh
TAFFISH_BOLTZ_DATA_PATH=/shared/taffish/models/boltz/2.2.1 \
  taf-boltz boltz-check-assets

TAFFISH_BOLTZ_DATA_PATH=/shared/taffish/models/boltz/2.2.1 \
  taf-boltz boltz predict input.yaml --out_dir boltz-out
```

Automatic mounts are read-only. Disable discovery and use a manual backend
mount when site policy requires it:

```sh
TAFFISH_BOLTZ_AUTO_MOUNT=0 \
TAFFISH_DOCKER_RUN_ARGS="-v /shared/boltz:/opt/boltz-cache:ro" \
  taf-boltz boltz-check-assets
```

Use `TAFFISH_PODMAN_RUN_ARGS` for Podman or
`TAFFISH_APPTAINER_RUN_ARGS="--bind /shared/boltz:/opt/boltz-cache:ro"` for
Apptainer. A symlink is useful only when its resolved target is visible to the
selected backend. Rootful Docker may create downloaded host files as root;
prepare the personal cache with a rootless backend or repair ownership afterward.

#### Offline transfer and guarded downloads

For offline use, prepare and validate the complete cache on a networked host,
transfer the whole directory, then select it with `TAFFISH_BOLTZ_DATA_PATH`.
Predictions do not require network when model assets and MSA inputs are local.

The guarded `boltz` command refuses incomplete caches before upstream can start
its automatic download. For an intentional one-off upstream download, provide a
writable cache mount and opt in explicitly:

```sh
TAFFISH_BOLTZ_ALLOW_DOWNLOAD=1 \
TAFFISH_DOCKER_RUN_ARGS="-v $PWD/boltz-cache:/opt/boltz-cache" \
  taf-boltz boltz predict input.yaml --out_dir boltz-out
```

The TAFFISH helper is preferred because it pins source revisions, sizes, and
checksums. `boltz-upstream` bypasses the guard and is intended only for expert
debugging.

</details>

### Remote MSA Service

Without `--use_msa_server`, protein inputs need a local MSA path or
`msa: empty`; this is the fully offline path. With `--use_msa_server`, Boltz
calls the configured MMseqs2 API (ColabFold by default):

```sh
taf-boltz boltz predict input.yaml \
  --use_msa_server \
  --msa_server_url https://api.colabfold.com \
  --out_dir boltz-out
```

The wrapper passes through nonempty host values of `BOLTZ_MSA_USERNAME`,
`BOLTZ_MSA_PASSWORD`, and `MSA_API_KEY_VALUE` to Docker/Podman without putting
their values into `main.taf`. CLI credential options remain available upstream.
Network availability, service policy, credentials, and remote result stability
are outside the offline app contract.

### TAFFISH help

```sh
taf-boltz-v2.2.1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/boltz/2.2.1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Inputs

YAML is the preferred input format. It can describe `protein`, `dna`, `rna`,
and `ligand` entities. Ligands may use a CCD identifier or a SMILES string.
Protein entries normally provide `msa: path/to/input.a3m`; `msa: empty` selects
single-sequence mode. FASTA remains accepted by upstream but is deprecated.

The input may be one `.yaml`/`.yml`/`.fasta` file or a flat directory of such
files. Relative MSA and template paths are resolved inside the container, so
keep them under the mounted working directory or add an explicit backend mount.
The complete YAML schema is in the
[upstream prediction manual](https://github.com/jwohlwend/boltz/blob/v2.2.1/docs/prediction.md).

### Output Notes

For input `input.yaml` and `--out_dir boltz-out`, upstream writes under:

```text
boltz-out/boltz_results_input/
  processed/
  predictions/input/
    input_model_0.cif
    confidence_input_model_0.json
    pae_input_model_0.npz
    pde_input_model_0.npz
    plddt_input_model_0.npz
    affinity_input.json           # only for requested affinity prediction
```

Exact files depend on `--output_format`, diffusion sample count, affinity,
full PAE/PDE, and embedding options. Upstream may reuse processed data and
existing predictions unless `--override` is supplied.

## Technical Details

Release: [v2.2.1-r1](https://github.com/taffish/boltz/tree/v2.2.1-r1) · [Package manifest](https://github.com/taffish/boltz/blob/3d6f10fb6d92812b178c25a84b78ca05a40a1c3b/taffish.toml) · Image: `ghcr.io/taffish/boltz:2.2.1-r1`

<details>
<summary>Package overview</summary>

`boltz` packages [Boltz](https://github.com/jwohlwend/boltz) for TAFFISH.

Package identity:

- name: `boltz`
- command: `taf-boltz`
- kind: `tool`
- version: `2.2.1-r1`
- license: Apache-2.0
- upstream: <https://github.com/jwohlwend/boltz>

</details>

<details>
<summary>What This App Packages</summary>

This app builds Boltz 2.2.1 from the pinned upstream `v2.2.1` source archive.
It provides the upstream CLI and Python API, CUDA-enabled PyTorch and
cuEquivariance on `linux/amd64`, and a native CPU runtime on `linux/arm64`.

The multi-gigabyte Boltz-1 and Boltz-2 checkpoints and chemical component data
are external. TAFFISH helper commands download exact, checksum-bound assets to
a persistent host cache; the wrapper discovers and mounts that cache read-only.
The guarded `boltz` command refuses an accidental first-run download by default.

</details>

<details>
<summary>Scope</summary>

This app supports:

- Boltz-2 structure prediction for proteins, DNA, RNA, ligands, and complexes
- Boltz-2 protein-small-molecule affinity prediction
- Boltz-1 structure prediction through `--model boltz1`
- YAML inputs, deprecated upstream FASTA inputs, and directory batches
- custom or empty protein MSA, optional remote MMseqs2 MSA generation,
  templates, modified residues, cyclic polymers, and bond/pocket/contact
  constraints
- mmCIF or PDB structures, confidence JSON, affinity JSON, PAE/PDE/PLDDT NPZ,
  and optional model embeddings
- local, shared, or manually mounted model caches
- NVIDIA GPU access on `linux/amd64` and CPU fallback on both architectures

This release does not bundle model assets, training datasets, or a local MSA
database/server. The pinned upstream source, docs, examples, and training code
remain under `/opt/boltz/source`, but the image is validated as an inference
runtime rather than a complete training appliance.

</details>

<details>
<summary>Container Contents</summary>

- `boltz`: guarded upstream CLI with platform normalization
- `boltz-upstream`: unguarded upstream CLI used internally
- `boltz-download-assets`: resumable download and SHA256 verification helper
- `boltz-check-assets`: cache size/checksum and optional checkpoint-load helper
- `python` / `python3` / `torchrun`: Python and PyTorch runtime
- `/opt/boltz/source`: pinned upstream source, examples, scripts, and docs
- `/opt/boltz/share/python-packages.txt`: resolved Python package inventory
- `/opt/boltz/share/system-packages.tsv`: Debian runtime package inventory

</details>

<details>
<summary>Platform and Resources</summary>

- `linux/amd64`: CUDA-enabled PyTorch and cuEquivariance are included. An
  NVIDIA GPU, compatible host driver, and Docker/Podman/Apptainer GPU plumbing
  are recommended for production inference.
- `linux/arm64`: native CPU-only image. The wrapper selects
  `--accelerator cpu --no_kernels` automatically unless CPU was already chosen.
- `TAFFISH_BOLTZ_GPU=auto` is the default. On an x86_64 Linux NVIDIA host the
  wrapper adds the backend GPU argument. Set it to `1` to force or `0` to disable.
- Shared memory defaults to 8 GB for Docker/Podman. Override with
  `TAFFISH_BOLTZ_SHM_SIZE`, for example `16g`.
- CPU inference is supported but can be dramatically slower and more memory
  intensive than GPU inference. Real requirements scale with token count,
  MSA depth, diffusion samples, and requested outputs.

</details>

<details>
<summary>Boundaries</summary>

- Affinity is supported only by Boltz-2 and is scientifically intended for one
  small-molecule ligand bound to a protein target. Upstream warns that affinity
  output for DNA/RNA/cofactor targets is unreliable.
- `msa: empty` is convenient for offline testing but may reduce prediction
  accuracy. Production protein work should use suitable precomputed MSA or a
  deliberately configured MSA service.
- This app packages upstream inference behavior; it does not independently
  validate scientific accuracy, calibration, or suitability for clinical use.
- Training and upstream benchmark reproduction require large datasets and
  resources not included in the image. The preserved upstream `scripts/`
  include optional data-processing/evaluation paths that call MMseqs2,
  OpenStructure, nested Docker/sudo, or site-specific datasets; those external
  tools are not part of the supported `boltz predict` runtime.

</details>

<details>
<summary>Testing</summary>

Dockerfile and index smoke cover exact package identity, CLI and prediction
help, core Python/native dependency imports, architecture-specific
cuEquivariance policy, cache helper plans and failure behavior, the no-download
guard, input discovery, and a real CPU tensor path through Boltz's triangular
multiplication layer. Every index smoke entry is independent and offline-safe.

These checks do not download production assets or run a full neural-network
prediction. Release acceptance separately used the checksum-valid official
Boltz-2 cache and the final TAFFISH wrapper under `--network none` to predict a
small protein/ssDNA complex, producing mmCIF, confidence JSON, PAE/PDE/PLDDT,
and processed-manifest outputs. GPU hardware correctness and remote MSA service
availability still require site-specific testing.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

TAFFISH packaging files are Apache-2.0. Boltz source and the pinned Boltz-1 and
Boltz-2 model repositories are MIT licensed. Bundled Python, CUDA, and system
components retain their own licenses; their installed metadata and notices are
preserved in the image.

For Boltz-2, cite the upstream work described at
<https://doi.org/10.1101/2025.06.14.659707>. Boltz-1 citation details and current
guidance are available from the [upstream repository](https://github.com/jwohlwend/boltz).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
