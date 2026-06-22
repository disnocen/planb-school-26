# FROST/BIP445 Bitcoin Developer Workshop

This repository contains a 90-minute developer workshop about FROST threshold Schnorr signing for Bitcoin, centered on the proposed BIP445 signing protocol for BIP340-compatible signatures.

The goal is not to teach every detail of threshold cryptography. The goal is to make Bitcoin developers touch the moving parts that matter when threshold signing becomes application code: signer shares, nonces, public nonces, session contexts, partial signatures, aggregation, BIP340 verification, and blame.

> Warning: this repository is educational. Do not use this code, fixtures, or reference implementation wiring in production wallets.

## What Students Should Learn

- FROST is not Bitcoin multisig on-chain.
- FROST is an off-chain threshold signing protocol that produces one ordinary BIP340 signature.
- Bitcoin verifies `Q, m, sig`. It does not verify the FROST transcript.
- A signer secret share is long-term secret material.
- A secnonce is per-session secret material and must be consumed once.
- Public nonces, partial signatures, signer IDs, and the final signature cross the coordinator boundary.
- Partial signature verification gives a blame mechanism for invalid contributions.
- FROST security depends as much on the signer state machine as on the elliptic curve equations.

## Setup

Use Python 3.11 or newer.

```bash
cd frost-bip445-workshop
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make fetch-bip445
make fixtures
make test
make exercise1
```

The `make setup` target is also available:

```bash
make setup
```

## Fetching BIP445

The workshop adapter expects the BIP445 draft/reference repository at:

```text
vendor/bip-frost-signing
```

Fetch it with:

```bash
make fetch-bip445
```

This target intentionally does not update an existing `vendor/bip-frost-signing` checkout. If the checkout already exists, it prints the current commit and leaves the local copy untouched. This protects the workshop from accidentally moving to a newer draft/reference state.

The current workshop has been tested with:

```text
siv2r/bip-frost-signing commit 63cf0cc986d98a326245a2811eae4eef256cc80d
```

The adapter prints the active backend at runtime.

## Running Exercises

Instructor solutions:

```bash
make exercise1
make exercise2
make exercise3
```

Student TODO files:

```bash
python exercises/exercise_1_happy_path/01_student_todo.py
python exercises/exercise_2_nonce_failure/01_student_todo.py
python exercises/exercise_3_bad_partial_sig/01_student_todo.py
```

Exercise 1 can run all valid 2-of-3 signer subsets:

```bash
python exercises/exercise_1_happy_path/00_instructor_solution.py --signers 1,2
python exercises/exercise_1_happy_path/00_instructor_solution.py --signers 1,3
python exercises/exercise_1_happy_path/00_instructor_solution.py --signers 2,3
```

Instructor-only secret printing is available for discussion:

```bash
python exercises/exercise_1_happy_path/00_instructor_solution.py --show-secrets
```

Do not log secret nonces or secret shares in real systems.

## Running Tests

```bash
make test
```

Raw command:

```bash
PYTHONPATH=src pytest -q
```

## Slides And Worksheet

- Slides: `slides/frost_bip445_workshop.md`
- Student worksheet: `worksheets/student_worksheet.md`
- Instructor answer key: `worksheets/instructor_answer_key.md`

The slide deck is Marp-compatible. If Marp is installed:

```bash
make slides
```

If Marp is not installed, read the Markdown directly.

## Intentionally Out Of Scope

- Distributed key generation.
- Share backup.
- Share refresh.
- Hardware signer UX.
- PSBT policy.
- Full Bitcoin transaction construction.
- Production wallet architecture.
- Network protocols.

Exercise 1 signs a 32-byte digest. In a real Taproot spend, Bitcoin transaction sighash logic would produce that digest.

## Troubleshooting

`BIP445 reference implementation not found`

Run:

```bash
make fetch-bip445
make fixtures
```

`ModuleNotFoundError: frost_workshop`

Run from the repository root, or use:

```bash
PYTHONPATH=src python exercises/exercise_1_happy_path/00_instructor_solution.py
```

`python3.11: command not found`

Use any Python 3.11+ interpreter:

```bash
make PYTHON=python3 test
```

`Marp is not installed`

This only affects slide rendering. The Markdown slide deck remains readable.

## Sources And Further Reading

- BIP445 draft/reference implementation: <https://github.com/siv2r/bip-frost-signing>
- BIP340 Schnorr signatures: <https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki>
- BIP341 Taproot: <https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki>
- BIP327 MuSig2: <https://github.com/bitcoin/bips/blob/master/bip-0327.mediawiki>
- ChillDKG background: <https://github.com/BlockstreamResearch/bip-frost-dkg>

Reference implementation warning: the BIP445 Python code is for demonstration/specification purposes, not production.
