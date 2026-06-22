---
marp: true
title: FROST for Bitcoin Developers
description: A 90-minute BIP445-oriented workshop about threshold Schnorr signing for Bitcoin developers
theme: default
paginate: true
---

# FROST for Bitcoin Developers

Threshold Schnorr signing, BIP340 compatibility, and the bugs developers actually create

---

# The one-sentence model

FROST lets t of n participants cooperatively produce one ordinary BIP340 signature.

Bitcoin sees:
- one x-only public key
- one 32-byte message digest
- one 64-byte Schnorr signature

Bitcoin does not see:
- threshold
- signer list
- partial signatures
- secret shares

---

# What BIP445 is doing

BIP445 adapts FROST signing to Bitcoin's BIP340 world.

Why this matters:
- BIP340 uses x-only public keys
- Taproot uses BIP340 signatures
- Bitcoin wallets need key tweaking
- RFC FROST is not directly enough for Bitcoin wallet integration

---

# What BIP445 is not doing

BIP445 is signing, not key generation.

Out of scope today:
- DKG
- share backup
- share refresh
- hardware signer UX
- PSBT policy
- production wallet architecture

Today: one controlled signing session.

---

# The objects

Long-term:
- threshold public key
- signer public shares
- signer secret shares

Per session:
- message digest
- secret nonces
- public nonces
- aggregate nonce
- partial signatures
- final signature

---

# The two-round signing flow

Round 1:
Signer_i -> Coordinator: pubnonce_i

Coordinator:
aggnonce = NonceAgg(pubnonces)

Round 2:
Coordinator -> Signers: session context
Signer_i -> Coordinator: partial_sig_i

Coordinator:
sig = PartialSigAgg(partial_sigs)

Verifier:
BIP340Verify(Q, m, sig) = true

---

# Exercise 1

Exercise 1: Happy path

Goal:
Produce a valid BIP340 signature using 2 of 3 FROST signers.

You should be able to point to:
- what is secret
- what is public
- what goes over the wire
- what Bitcoin verifies

---

# The toxic waste slide

Secret nonces are toxic waste.

A secnonce should be:
- generated locally
- bound to one session
- used once
- never logged
- erased or marked consumed
- impossible to reuse accidentally

---

# Exercise 2

Exercise 2: Nonce failure

You will see why a normal-looking state bug can become a cryptographic failure.

The dangerous pattern:
- generate nonce
- store nonce
- retry session
- accidentally reuse nonce

---

# Blame

Threshold signing needs blame.

If one signer sends an invalid partial signature:
- aggregation should not blindly continue
- the invalid contribution should be identified
- the system needs a policy response

---

# Exercise 3

Exercise 3: Bad partial signature

You will:
- produce valid partial signatures
- corrupt one byte
- identify the bad signer
- refuse aggregation

---

# Coordinator threat model

The coordinator should not learn secrets.

But it can still cause trouble:
- wrong signer set
- wrong message
- stale session
- reordered messages
- invalid aggregation
- denial of service

Design APIs to bind the full session context.

---

# Developer checklist

Checklist:
- Never expose raw secnonces casually
- Bind nonce use to a session
- Authenticate signer identities
- Verify partial signatures before aggregation
- Treat retries as new sessions
- Handle x-only keys and tweaks deliberately
- Do not confuse signing with DKG
- Do not use reference code in production

---

# Closing

FROST moves complexity off-chain.

That is powerful:
- smaller on-chain footprint
- better privacy
- flexible custody policies

But it changes the failure surface:
- state machines
- nonces
- coordination
- blame
- wallet policy
