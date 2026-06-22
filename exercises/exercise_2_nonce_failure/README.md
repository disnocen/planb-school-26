# Exercise 2: Nonce Failure and State-Machine Danger

The secret nonce is toxic waste. If a signer reuses nonce material across signing sessions, the signer's long-term secret share can be exposed or the threshold security model can collapse.

Most FROST bugs will not look like broken elliptic curve math. They will look like ordinary state-management bugs.

## What To Run

```bash
make exercise2
python exercises/exercise_2_nonce_failure/01_student_todo.py
```

## What This Demonstrates

Part A shows a consume-once signer state machine: generate a nonce, use it once, then reject reuse.

Part B uses a simplified Schnorr equation:

```text
s1 = k + e1*x mod q
s2 = k + e2*x mod q
x = (s1 - s2) / (e1 - e2) mod q
```

This is not a complete BIP445 attack implementation. It demonstrates the Schnorr-style nonce reuse algebra that motivates the BIP445 nonce-handling warnings.

## Design Lessons

- Secret nonces should be generated locally.
- Secret nonces should not be logged.
- A secnonce should be bound to one session and consumed once.
- Caller-managed raw nonce material is dangerous.
- Retries must create new sessions carefully.
- FROST makes nonce handling more operationally complex because several parties and a coordinator participate in the transcript.
