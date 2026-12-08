# Publication evidence redactions

The source workspace retains the original frozen logs and manifest. In this publication copy, absolute checkout prefixes in Python stack frames were replaced by repo-relative paths. Failure lines, assertions, line numbers and test counts are retained. These four logs have new hashes.

From the archive root, run `shasum -a 256 -c evidence/phase3a/manifest.sha256`. The publication manifest replaces three checksums, carries 44 entries forward unchanged and adds an entry for the separately archived failing-gate log. No trace, protocol or benchmark result was altered.

Original manifest SHA-256 · `30822b3b7b7ba4bd125a76cf89d3d1f6260601e673158a8bea54744d6ecc9940`

Publication manifest SHA-256 · `a96b384fc2c2c739761debd65a60e5dc29b93771e58ccd1116d5f6c942e276f8`

| Path | Prefixes removed | Original SHA-256 | Publication SHA-256 |
|---|---:|---|---|
| `evidence/phase3a/bypass.log` | 1 | `03326098492a9cd55ac0dcc4fb1d622861e1b6c5ed8d7d1d354581f5bc3934a0` | `01c7b8ce7e90f44539cb8dab9318e1bad18d81a5eec03592096f413089c9f03c` |
| `evidence/phase3a/no_keys.log` | 1 | `8a50617f20dd9ebc7c414eabe339244cd646460799bab291aa2eb8e32b7fe142` | `331e332c9816ca45fe900202ae1de28dbc6ebe9cd0ae26853cd9d4e7cd23596c` |
| `evidence/phase3a/no_verify.log` | 1 | `5f62791c4df74c2005f9e29d725ebc8f8e3ea8cb75463a600eb1a79a7d0cc39b` | `d307e4480667f0fda5933ee9870297d7af834afd030d60525fd976281a27b7d7` |
| `evidence/phase3a/gate-fail.log` | 7 | `6649ac6f11776350132d874de146cc036de07b936ad45a6d70925ecb4f92aff7` | `68aa233fcbb7f2fa377ee280d32305c2703f77f9e192bfbd571f190a86cf0f9f` |
