# FROST/BIP445 Developer Workshop Answer Key

## Exercise 1: Happy Path

1. Long-term secrets: signer secret shares.

2. Per-session secrets: secret nonces / secnonces.

3. Safe coordinator values: public nonces, public shares, partial signatures, final signature, signer IDs, message digest, public key.

4. Bitcoin verifies: x-only public key, message digest, 64-byte BIP340 signature.

5. The final signature does not reveal which two signers participated.

## Exercise 2: Nonce Failure

1. Reused value: the secret nonce or nonce scalar in the simplified demo.

2. Reuse is dangerous because two equations with the same nonce can reveal long-term secret material.

3. API prevention: consume-once nonces, session binding, no logging, no caller-managed nonces, monotonic session IDs, state machine checks.

## Exercise 3: Bad Partial Signature

1. Signer 3 was corrupted.

2. The code re-ran partial signature verification against each signer's public share, public nonce, partial signature, and session context.

3. A production wallet should refuse aggregation, identify/blame the signer, retry with a new session or different signer set, log safely, alert the user/operator, and apply policy.
