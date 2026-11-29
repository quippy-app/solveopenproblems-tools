# Records

Each problem asks for a finite construction. The verifier checks it and computes
its score. A valid submission takes the record if its score is strictly better
than the published threshold and all valid submissions already recorded. Ties
leave the record unchanged. Compare integer and rational scores exactly, using
`fractions.Fraction` for strings such as `"9/8"`.

## Package

- `problem.json` defines the problem, scoring direction, input and resource
  limits, and published record. The record includes credit, a primary source,
  a quotation and the baseline filename when available. An opposing bound is
  optional and uses the same units as the score.
- `verify.py` is a standalone Python 3 standard-library program. Run it as
  `python3 -I verify.py < submission.txt`. It prints one JSON line with
  `valid`, `score`, and `message`. Invalid submissions exit 0 with a null
  score. Internal errors use a nonzero exit. The host enforces the declared
  time and memory limits independently.
- `baseline.txt`, when shipped, is a licensed example. Its score matches the
  record unless the manifest gives a separate `baselineValue`. The `licence`
  field credits the data, links to the source and describes any conversion.
- `test_verify.py` exercises the CLI, including invalid inputs and the
  baseline. Each problem directory has `__init__.py` for unittest discovery.

Run a package's tests from its own directory.

```sh
python3 -I -S -B -m unittest discover -s . -p test_verify.py
```

See [NOTICE](../NOTICE) for licenses and data credit.
