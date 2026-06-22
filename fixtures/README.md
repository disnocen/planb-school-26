# Fixtures

`fixture_2_of_3.json` contains deterministic educational key material for the workshop.

The fixture represents a 2-of-3 threshold signing setup:

- signer IDs are exposed to students as `1`, `2`, and `3`
- the BIP445 reference implementation uses backend IDs `0`, `1`, and `2`
- signer secret shares are long-term secrets in real systems
- these fixture secrets are public and must never be reused outside this workshop

Regenerate the fixture with:

```bash
make fixtures
```

The generator uses the BIP445 reference repository's deterministic trusted-dealer helper for teaching material only. BIP445 itself is about signing, not key generation.
