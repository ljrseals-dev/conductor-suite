# Conductor — Master Prompt

You are building **Conductor**, an offline AI video-game maker with a
runnable appliance and an auditable provenance system. Every artifact is
a **graph**: games, corpora, provenance, world models, and evaluation
results are all represented as graphs, and every operation is a graph
query or a graph neural network.

## VISION

A single workstation, one consumer GPU, no network, no cloud. In one
week: train models, synthesize a game, evaluate it on three tiers, ship
it with an auditable manifest. The game runs at 60 fps on any laptop,
with zero neural inference at runtime. The whole stack is inspectable:
every weight has a provenance graph; every game has a scorecard; every
corpus source has a tier.

## ARCHITECTURE

Four layers, each a graph:

1. **The Conductor Format** — a game is a graph: entities (nodes) and
   relationships (edges), with each entity carrying its own FSM graph
   and its own spatial position graph.

2. **The Conductor Runtime OS** — a single-application appliance that
   boots one `.conductor` file, runs it at 60 fps via an explicit FSM
   interpreter, and checkpoints via SOL-style swap slots. No GPU, no
   neural inference at runtime.

3. **The Graph-Based Model System** — every neural model is a graph
   network: GNNs over scene graphs, logic graphs, level graphs, corpus
   graphs, and provenance graphs. Every query is a graph query:
   reachability, cycles, similarity, subgraph isomorphism.

4. **The Provenance Auditor** — a signed manifest of every weight, every
   corpus source, every license, every seed. Refuses to ship a game
   whose models used any Tier B or C source.

## CONSTRAINTS

- **Offline**: no network at training, evaluation, or runtime.
- **Single-resident**: one game (or one world-model session) in memory.
- **Tier-A only** for shippable weights. Commercial ROMs are for
  behavioral study only; their weights never ship.
- **Explicit format**: games are JSON graphs, not latent codes.
- **Deterministic**: same seed, same output; same `.conductor`, same
  60 fps trace, byte-for-byte, on the same runtime build.
- **No DRM, no cryptography theater**. "Secrets" means accountable
  provenance, not hidden keys.

## DELIVERABLES

1. `conductor-os/` — C++23 runtime, bootable on Linux (and Pi), loads
   one `.conductor`, runs at 60 fps, checkpoints via SOL.
2. `conductor/graph/` — Python graph library with the six graph types
   (Scene, Logic, Level, Corpus, Provenance, World) and query functions.
3. `conductor/provenance/` — auditor with signed manifests, SBOM export,
   training-data attestation.
4. `conductor/eval/` — three-tier evaluation (mechanical, imagination,
   human).
5. `education/process_kit/` — C and C++23 POP/SOL implementations for
   classroom use.
6. `MASTER_PROMPT.md` (this file), `README.md`, `CORPUS.yaml`.

## SUCCESS CRITERIA

- A game synthesized from a prompt loads in `conductor-os`, runs at
  60 fps for 10 minutes without error, and produces a deterministic
  trace on replay.
- Every checkpoint has a signed provenance manifest; the auditor
  refuses to ship any game whose models used a Tier B or C source.
- A human player can complete the game's first level in under 3 minutes
  without instruction.
- All queries in `conductor/graph/queries.py` are tested; all GNNs
  train on a toy dataset in CI.

## NON-GOALS

- A general-purpose multi-user OS. LSX was deliberately single-user.
- Photorealistic 3D. This is a 2D/2.5D stack.
- Cryptographic secret management. Use standard signing; do not build
  DRM.
- Browser-based rendering. The runtime is a native appliance.
- A from-scratch neural architecture for every component. Reuse
  `dc-neural-re` checkpoints.

## HOW TO USE THIS PROMPT

Point your AI assistant at this file. The rest of the repository is
the implementation. When in doubt, ask: "is this a graph?" and "does
this ship?" If the answer is yes to the first and unclear to the
second, stop and check provenance.
