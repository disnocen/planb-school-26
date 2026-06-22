# Exercise 1: Happy Path 2-of-3 FROST Signing

## Learning Objectives

- Produce one valid BIP340 signature using two out of three FROST signers.
- Identify the signer secret share as long-term secret material.
- Identify the secnonce as per-session secret material.
- See that pubnonces, partial signatures, and the final signature cross the coordinator boundary.
- Verify the final output with ordinary BIP340 verification.

FROST changes who can produce the signature, not what Bitcoin verifies. Bitcoin still verifies a normal BIP340 signature.

## What To Run

```bash
make exercise1
python exercises/exercise_1_happy_path/01_student_todo.py
```

The instructor solution defaults to selected signers `[1, 3]`. You can try other valid 2-of-3 subsets:

```bash
python exercises/exercise_1_happy_path/00_instructor_solution.py --signers 1,2
python exercises/exercise_1_happy_path/00_instructor_solution.py --signers 2,3
```

## What To Observe

- Round 1 sends public nonces to the coordinator.
- Round 2 sends partial signatures to the coordinator.
- The final output is a 64-byte BIP340 signature.
- Bitcoin verifies `Q, m, sig`. It does not verify the FROST transcript.

## What Not To Infer

- This is not production wallet code.
- The fixture uses public educational secret shares.
- This exercise signs a 32-byte message digest, not a full transaction.
- In a Taproot spend, Bitcoin transaction sighash logic would produce the 32-byte digest.
