# FROST/BIP445 Developer Workshop Worksheet

## Exercise 1: Happy Path

1. Which values are long-term secrets?

Answer:

2. Which values are per-session secrets?

Answer:

3. Which values are safe to send to the coordinator?

Answer:

4. What does Bitcoin verify at the end?

Answer:

5. Does the final signature reveal which two signers participated?

Answer:

## Exercise 2: Nonce Failure

1. What value was reused?

Answer:

2. Why is reuse dangerous?

Answer:

3. What API design would prevent this?

Answer:

## Exercise 3: Bad Partial Signature

1. Which signer was corrupted?

Answer:

2. How did the code identify the bad signer?

Answer:

3. What should a production wallet do after detecting this?

Answer:

## Final Checklist

Write three implementation rules you would enforce in a FROST signer API:

1.
2.
3.
