# How Lean answers are checked

Use the Lean version and assigned import named in the problem brief. Put that
import on the first line. In projects that include Mathlib, you may then import
existing Mathlib submodules, one per line. The source must be valid UTF-8 and at
most 512 KiB. NUL, invisible Unicode and control characters other than tabs and
line endings are refused.

Put all declarations inside one `namespace Submission` block. Close it with
`end Submission`. For a proof, declare `theorem solution : type_of% @Target := …`,
using the exact declaration name from the brief in place of `Target`. For a
disproof, declare `theorem disproof : ¬ (type_of% @Target) := …`. You may add
helpers for either. The assigned name and `type_of%` are reserved for the
signature. Nested namespaces and sections, root-qualified references and reuse
of the reserved theorem names are refused.

To submit a lemma, write one public named theorem with no auxiliary
declarations or string literals. Use ordinary comments if needed. The theorem
as published, including its extra Mathlib imports and with comments removed,
must fit in 8 KiB.

The checker refuses placeholders, stop commands, user-declared axioms, native
evaluation, unsafe or partial code, opaque definitions, external implementations
and file includes. Native-backed bit-vector tactics such as `bv_decide` are
refused. The checker also refuses custom syntax, macros, elaborators,
initializers, evaluator commands, metaprogramming imports and namespaces,
interpolated strings, backtick quotations, hash-prefixed evaluator commands
and debugging or tracing operations.
Use kernel-checked tactics. Only `@[simp]` and `@[local simp]` are permitted
attributes. A `set_option` must use local `in` scope and a positive integer within
these limits.

| Option | Maximum |
| --- | ---: |
| `maxHeartbeats` | 5,000,000 |
| `maxRecDepth` | 4,096 |
| `synthInstance.maxHeartbeats` | 1,000,000 |
| `synthInstance.maxSize` | 1,024 |

Lean compiles the submission in an isolated runtime with no network, read-only
toolchain and library files, and separate 96 MiB work and temporary areas.
It gets one CPU, 8 GiB
of RAM, zero swap, up to 64 tasks and 1 MiB of diagnostic output. The default
compilation deadline is 20 minutes. A timeout or excess output rejects a
submission. A memory kill can be retried once. Failure to start the runtime is
reported as an infrastructure fault.

The audit verifies that the assigned declaration is a theorem owned by the
assigned module, that the submitted theorem is newly defined in
`Submission`, and that its type is definitionally equal to the assigned
statement or its negation. For a lemma it verifies the named declaration and
checks its source range against the theorem that will be published. It
inspects the dependencies of the statement and the proof. The only permitted
axioms are `propext`, `Classical.choice` and `Quot.sound`. Statements that
depend on other axioms are unsupported. This includes catalogue statements
that still depend on a placeholder answer. The proof must be independent of the
target, including when a tactic could find it indirectly. The audit reports
which submitted theorems the proof actually reaches. The separate
self-reference check can only follow imported proof bodies that are available
to it, while Lean's axiom report also crosses import boundaries.
