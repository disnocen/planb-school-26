# Exercise 3: Bad Partial Signature and Blame

In threshold signing, one bad participant can abort the session. The system needs a way to identify whose contribution is invalid.

## What To Run

```bash
make exercise3
python exercises/exercise_3_bad_partial_sig/01_student_todo.py
```

## What This Demonstrates

- A coordinator that aggregates blindly can waste time or produce invalid final signatures.
- Partial signature verification gives a blame mechanism.
- Blame does not solve all liveness problems.
- If a signer withholds a nonce or partial signature, the protocol may need a new signing set or a new session.
- In a real wallet, bad behavior should affect policy: retry, exclude, alert, rotate, or escalate.

## What To Observe

The script first verifies both partial signatures as valid. It then flips one byte in signer 3's partial signature, re-runs verification, identifies signer 3 as invalid, and refuses aggregation.
