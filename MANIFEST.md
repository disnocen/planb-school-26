# Manifest

| Path | Purpose | Run by student? | Run by instructor? |
|---|---|---:|---:|
| README.md | Main setup and usage instructions | Yes | Yes |
| MANIFEST.md | File inventory and completion notes | Yes | Yes |
| LICENSE | Workshop license | No | No |
| Makefile | Setup, fixture, test, exercise, and slide targets | Yes | Yes |
| pyproject.toml | Python package metadata | No | Yes |
| requirements.txt | Minimal Python dependencies | Yes | Yes |
| .gitignore | Local build/cache/vendor ignore rules | No | Yes |
| slides/frost_bip445_workshop.md | Lecture slides | Yes | Yes |
| slides/assets/README.md | Placeholder and notes for slide assets | No | Yes |
| worksheets/student_worksheet.md | Student worksheet | Yes | Yes |
| worksheets/instructor_answer_key.md | Worksheet answer key | No | Yes |
| src/frost_workshop/__init__.py | Python package marker | No | No |
| src/frost_workshop/bip445_adapter.py | Stable workshop API over BIP445 reference code | Yes | Yes |
| src/frost_workshop/fixtures.py | Fixture generation command | No | Yes |
| src/frost_workshop/pretty.py | Terminal formatting helpers | No | Yes |
| src/frost_workshop/safety.py | Educational and secret-printing warnings | Yes | Yes |
| src/frost_workshop/types.py | Workshop dataclasses | Yes | Yes |
| src/frost_workshop/simple_bip340.py | Stable BIP340 verification wrapper | Yes | Yes |
| src/frost_workshop/educational_nonce_attack.py | Algebra-only nonce reuse demo | Yes | Yes |
| exercises/exercise_1_happy_path/README.md | Exercise 1 instructions | Yes | Yes |
| exercises/exercise_1_happy_path/01_student_todo.py | Student exercise 1 | Yes | No |
| exercises/exercise_1_happy_path/00_instructor_solution.py | Instructor solution 1 | No | Yes |
| exercises/exercise_1_happy_path/expected_output.txt | Expected Exercise 1 output shape | Yes | Yes |
| exercises/exercise_2_nonce_failure/README.md | Exercise 2 instructions | Yes | Yes |
| exercises/exercise_2_nonce_failure/01_student_todo.py | Student exercise 2 | Yes | No |
| exercises/exercise_2_nonce_failure/00_instructor_solution.py | Instructor solution 2 | No | Yes |
| exercises/exercise_2_nonce_failure/expected_output.txt | Expected Exercise 2 output shape | Yes | Yes |
| exercises/exercise_3_bad_partial_sig/README.md | Exercise 3 instructions | Yes | Yes |
| exercises/exercise_3_bad_partial_sig/01_student_todo.py | Student exercise 3 | Yes | No |
| exercises/exercise_3_bad_partial_sig/00_instructor_solution.py | Instructor solution 3 | No | Yes |
| exercises/exercise_3_bad_partial_sig/expected_output.txt | Expected Exercise 3 output shape | Yes | Yes |
| fixtures/fixture_2_of_3.json | Deterministic 2-of-3 educational fixture | Yes | Yes |
| fixtures/README.md | Fixture notes and regeneration command | Yes | Yes |
| tests/test_exercise_1_happy_path.py | Exercise 1 tests | No | Yes |
| tests/test_exercise_2_nonce_failure.py | Exercise 2 tests | No | Yes |
| tests/test_exercise_3_bad_partial_sig.py | Exercise 3 tests | No | Yes |
| tests/test_adapter_contract.py | Adapter contract tests | No | Yes |
| vendor/bip-frost-signing/ | BIP445 draft/reference repo after `make fetch-bip445` | No | Yes |

## Verify Completeness

```bash
make fetch-bip445
make fixtures
make test
make exercise1
make exercise2
make exercise3
```

## Current Backend Status

The workshop is integrated with the real BIP445 Python reference implementation at `vendor/bip-frost-signing`. The `make fetch-bip445` target clones the tested reference commit when the checkout is missing, but it intentionally does not update an existing local checkout.

Tested reference commit:

```text
63cf0cc986d98a326245a2811eae4eef256cc80d
```

Educational fallback status:

```text
not used
```

## Limitations

- The BIP445 proposal is a draft.
- The Python reference implementation is not production code.
- The trusted-dealer fixture is educational and public.
- Exercise 1 signs a 32-byte digest, not a full Bitcoin transaction.
- Key generation, DKG, share backup, share refresh, hardware signer UX, PSBT policy, and production wallet architecture are out of scope.
