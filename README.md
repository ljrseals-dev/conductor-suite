# Conductor Suite

**Offline AI video-game maker** with a runnable appliance and an auditable
provenance system. Everything is a graph.

Version 0.1 · companion to dc-neural-re

A single workstation, one consumer GPU, no network. Train models, synthesize a
game, evaluate it on three tiers, ship it with an auditable manifest. The game
runs at 60 fps on any laptop with **zero neural inference at runtime**.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .

# Synthesize an editable stub (always JSON, never a latent)
conductor synth "a 2D platformer, double jump" --out output/stub.conductor --seed 42

# Validate + audit
conductor validate output/stub.conductor
conductor audit --corpus CORPUS.yaml --game output/stub.conductor

# Evaluate (mechanical + optional imagination)
conductor eval --game output/stub.conductor --out output/scorecard.json

# Export SBOM
conductor sbom --game output/stub.conductor --out output/sbom.json

# Build & run the C++23 appliance
cmake -S conductor-os -B build && cmake --build build
./build/conductor-runtime output/stub.conductor
```

## Layout

```text
Conductor/
├── MASTER_PROMPT.md          # source of truth for agents
├── CORPUS.yaml               # Tier-A ship policy
├── conductor-os/             # C++23 runtime appliance (POP/SOL)
│   ├── kernel/               # pop, sol, loader, runtime, checkpoint
│   ├── host/run_conductor.cpp
│   └── appliance/conductor.service
├── conductor/                # Python package
│   ├── graph/                # Scene, Logic, Level, Corpus, Provenance, World + GNN
│   ├── format/               # .conductor JSON graph format
│   ├── provenance/           # signed manifests, SBOM, attestation
│   ├── tools/                # recovery, playground, linter, prompt→stub
│   ├── eval/                 # mechanical · imagination · human · scorecard
│   └── cli.py
├── education/process_kit/    # POP/SOL C + C++23 lab
├── tests/
├── MANUAL.md                 # full system manual
└── kernel-c/ · kernel-cpp23/ # earlier LSX-faithful references
```

## Design principles

1. **Clean corpus only** for shippable weights (Tier A).
2. **Explicit format** — games are JSON graphs, not latent codes.
3. **Three-tier evaluation** — mechanical, imagination (world model), human.
4. **Auditable shipping** — every checkpoint has provenance; auditor refuses dirty sources.
5. **Single-resident appliance** — one game in memory; SOL-style checkpoints; no GPU at runtime.

## Non-goals

- General-purpose multi-user OS
- DRM / cryptographic secret management
- Photorealistic 3D
- Browser rendering

## Education kit

```bash
cc education/process_kit/pop_sol_c.c -o /tmp/pop_sol_c && /tmp/pop_sol_c
c++ -std=c++23 education/process_kit/pop_sol_cpp.cpp -o /tmp/pop_sol_cpp && /tmp/pop_sol_cpp
```

See `education/process_kit/LAB.md`.

## License

MIT (code). Assets and weights inherit Tier-A source licenses. See `CORPUS.yaml` and `docs/LEGAL.md`.
