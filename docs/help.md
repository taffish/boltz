boltz 2.2.1-r1

Purpose:
  Run Boltz-2 biomolecular structure and protein-ligand affinity prediction,
  or optional Boltz-1 structure prediction, from a pinned TAFFISH runtime.

Usage:
  taf-boltz -- --help
  taf-boltz boltz predict --help
  taf-boltz boltz predict INPUT.yaml --out_dir OUTPUT_DIR [OPTIONS]

First-time Boltz-2 cache setup:
  mkdir -p "$HOME/.local/share/taffish/models/boltz/2.2.1"
  cd "$HOME/.local/share/taffish/models/boltz/2.2.1"
  taf-boltz boltz-download-assets
  taf-boltz boltz-check-assets

Common workflows:
  taf-boltz boltz predict input.yaml --out_dir boltz-out
  taf-boltz boltz predict input.yaml --out_dir boltz-out --accelerator cpu
  taf-boltz boltz predict input.yaml --model boltz1 --out_dir boltz1-out

Packaged commands:
  boltz                    Guarded upstream CLI; default command.
  boltz-upstream           Unguarded upstream CLI for expert debugging.
  boltz-download-assets    Download pinned model and CCD assets with SHA256.
  boltz-check-assets       Validate cache size/SHA256 or load checkpoints.
  python, torchrun         Python and PyTorch runtime entry points.

Important predict options:
  --model boltz1|boltz2    Select model; default is boltz2.
  --out_dir PATH           Parent output directory.
  --accelerator gpu|cpu    GPU is upstream default; CPU is slower.
  --no_kernels             Disable CUDA kernels; added automatically for CPU.
  --output_format FORMAT   mmcif or pdb.
  --use_msa_server         Call a remote MMseqs2 service for missing MSA.
  --override               Reprocess and replace existing predictions.

Inputs:
  YAML                     Preferred. Supports protein, DNA, RNA, ligand,
                           templates, affinity, modifications, cyclic chains,
                           and bond, pocket, or contact constraints.
  FASTA                    Accepted by upstream but deprecated.
  Directory                Flat batch of YAML and FASTA inputs.
  Protein MSA              Use msa: PATH, or msa: empty for offline single-
                           sequence mode. Missing MSA needs --use_msa_server.

Key outputs:
  boltz_results_NAME/predictions/NAME/*_model_*.cif or .pdb
  confidence_*_model_*.json and PAE/PDE/PLDDT .npz files
  affinity_NAME.json when Boltz-2 affinity is requested
  processed/ inputs and manifests used by inference

Model cache details:
  Boltz-2 requires mols.tar plus extracted mols/, boltz2_conf.ckpt, and
  boltz2_aff.ckpt. Downloads total about 6.20 GB; extraction needs more space.
  Inspect without downloading:
    taf-boltz boltz-download-assets --dry-run
  Full validation and heavier checkpoint validation:
    taf-boltz boltz-check-assets
    taf-boltz boltz-check-assets --load-checkpoint
  Download defaults to the current directory; checking defaults to the mounted
  BOLTZ_CACHE. Both helpers accept --data-root for an explicit path.
  Optional Boltz-1 assets:
    taf-boltz boltz-download-assets --model boltz1
    taf-boltz boltz-check-assets --model boltz1
  Use --model all to prepare both sets. Interrupted .part files resume.
  Invalid files require an explicit --force before replacement.

Cache locations:
  Auto-discovery order:
    $HOME/.local/share/taffish/models/boltz/2.2.1
    $HOME/.cache/taffish/boltz/2.2.1
    /usr/local/share/taffish/models/boltz/2.2.1
    /opt/taffish/models/boltz/2.2.1
  Explicit personal or shared cache:
    TAFFISH_BOLTZ_DATA_PATH=/shared/boltz/2.2.1 \
      taf-boltz boltz-check-assets
  Automatic mounts are read-only at /opt/boltz-cache.
  Set TAFFISH_BOLTZ_AUTO_MOUNT=0 and use backend run args for manual mounts.

Network behavior:
  Prediction refuses an incomplete cache before upstream can silently download
  several gigabytes. Prefer boltz-download-assets. Expert opt-in requires a
  writable /opt/boltz-cache mount and TAFFISH_BOLTZ_ALLOW_DOWNLOAD=1.
  --use_msa_server is explicitly online. Without it, provide a local MSA or
  msa: empty. Docker/Podman pass through nonempty BOLTZ_MSA_USERNAME,
  BOLTZ_MSA_PASSWORD, and MSA_API_KEY_VALUE host variables.

Platform and resources:
  linux/amd64 includes CUDA PyTorch and cuEquivariance for NVIDIA GPU use.
  linux/arm64 is native CPU-only; CPU and --no_kernels are selected as needed.
  TAFFISH_BOLTZ_GPU=auto adds GPU arguments on x86_64 Linux NVIDIA hosts.
  Set TAFFISH_BOLTZ_GPU=0 to disable or 1 to force GPU arguments.
  Docker/Podman shared memory defaults to 8g; override with
  TAFFISH_BOLTZ_SHM_SIZE. CPU inference can be very slow.

Boundaries:
  Model assets, training datasets, and a local MSA server are not in the image.
  Upstream training/data/benchmark scripts are retained as source but their
  MMseqs2, OpenStructure, nested Docker, and large-data stack is not bundled.
  Affinity is Boltz-2 only and is intended for one small molecule plus protein.
  Upstream says affinity results for DNA/RNA/cofactor targets are unreliable.
  Smoke is offline and does not replace a full model inference or GPU test.

Detailed documentation:
  https://github.com/taffish/boltz
  https://github.com/jwohlwend/boltz/blob/v2.2.1/docs/prediction.md

Wrapper options:
  taf-boltz --help       Show this TAFFISH help.
  taf-boltz --version    Show TAFFISH wrapper version.
  taf-boltz --compile    Compile the TAFFISH wrapper.
  taf-boltz -- --help    Pass option-leading arguments to default boltz.

Notes:
  Use "taf-boltz boltz predict ...", not "taf-boltz predict ...". The latter
  asks command mode to find a separate executable named predict.
