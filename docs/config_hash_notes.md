# Config hash notes: E3-S2 (`config_hash()` in `src/stockopt/config.py`)

Learning notes for designing `config_hash()`. Work through the modules in order
and write your answers under each **Notes:**. The last module is where your
design goes. Nothing here is the finished function; that part is yours.

## Why this project needs it

`gold.allocation_decision_log` (design-plan §8) is an audit record. Each row stores
a config hash next to the git SHA and model versions. Months later, it should help
answer: *"Did these two rebalances run with the same settings?"*

Think of the hash as a **fingerprint**: a short string that stands in for the whole
config. It can tell you *whether* the config changed, but not *what* changed, and you
can't turn it back into the config.

## Module 1: What is a hash?

A hash function takes input of any size and returns a fixed-size output (a *digest*).
The properties that matter here:

- **Deterministic**: the same input always gives the same digest.
- **Avalanche effect**: a tiny input change gives a completely different digest.
- **Collision resistant**: finding two inputs with the same digest is impractical.
- **One-way**: you can't feasibly work back from the digest to the input. This is
  not encryption.

Read:

- [Cryptographic hash function (Wikipedia)](https://en.wikipedia.org/wiki/Cryptographic_hash_function): the introduction and "Properties"
- [Avalanche effect (Wikipedia)](https://en.wikipedia.org/wiki/Avalanche_effect): a short read
- [Git Objects (Pro Git)](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects): you already use hashes daily, since commit IDs are content hashes

Questions:

1. Which of the four properties does the decision log depend on most?
2. The log already stores the git SHA. What could the config hash tell you that the SHA can't?

Notes:

## Module 2: Hashing in Python

Python has two different things called "hash":

| | Built-in `hash()` | `hashlib` |
|---|---|---|
| Purpose | dict and set lookups | fingerprints of data |
| Input | hashable Python objects | **bytes** |
| Output | an integer | a digest, often shown as hex text |

Read:

- [`hashlib`](https://docs.python.org/3/library/hashlib.html): the "Usage" section; look for `sha256` and `hexdigest`
- [`object.__hash__`](https://docs.python.org/3/reference/datamodel.html#object.__hash__): read the note about string hashes and separate Python processes

Try it: run each line twice and compare.

```bash
python -c "print(hash('balanced'))"
python -c "import hashlib; print(hashlib.sha256(b'balanced').hexdigest())"
```

Questions:

1. What did you see, and why does it rule one of these out for a Delta table?
2. `hashlib` only accepts bytes. What has to happen to a config object first?

Notes:

## Module 3: From an object to stable bytes

This is the hard part of the task. Turning an object into text or bytes is
**serialization**. Making sure equal objects always produce the *same* bytes is
**canonicalization**. The hash is only as stable as the bytes you give it.

Read:

- [`json.dumps`](https://docs.python.org/3/library/json.html#json.dumps): focus on `sort_keys`, `separators`, and `default`
- [Pydantic serialization](https://pydantic.dev/docs/validation/latest/concepts/serialization/): compare Python mode with JSON mode
- [RFC 8785, JSON Canonicalization Scheme](https://www.rfc-editor.org/info/rfc8785/): optional; skim it to see that this is a known problem with a standard

Questions, using values from our `configs/`:

1. Two `sector_caps` blocks list the same sectors in a different order. Are they the same config? Would their serialized text match?
2. `inception_date: 2024-12-31` is loaded as a Python `date`. Can `json.dumps` handle it as is?
3. `universe` is a list. Should reordering the tickers change the hash? Is that the same case as question 1?

Notes:

## Module 4: The open question, raw files or validated model?

The build plan leaves this decision to you. It is a real tradeoff, not a trick.

- **Raw file bytes**: hash the contents of the YAML files.
- **Validated model**: hash the `ProjectConfig` after pydantic has parsed it.

Fill in "changes" or "same" for each row before choosing:

| What happened | Raw bytes | Validated model | What do I want? |
|---|---|---|---|
| A comment was added | | | |
| `0.20` became `0.2` | | | |
| Keys were reordered in `sector_caps` | | | |
| `risk_aversion` went from 5.0 to 6.0 | | | |
| A file was renamed, contents unchanged | | | |
| A new model field was added with a default, YAML untouched | | | |

The last row is the subtle one: think about what each answer means for comparing
new log rows with old ones.

Notes:

## Module 5: Design plan (fill in before coding)

- **Purpose in one sentence:**
- **Input** (file paths or a `ProjectConfig`?) **and why:**
- **Output** (type, length, full or shortened?):
- **Algorithm and why:**
- **Steps in plain English:**
- **Scope** (all six config files, or only those affecting allocation?):
- **What should change the hash:**
- **What should not change the hash:**

Tests to plan, each named for the behavior it proves:

- [ ] Same config gives the same hash
- [ ] A changed value gives a different hash
- [ ] A change I decided is irrelevant gives the same hash
- [ ] The hash is the same in a *separate Python process* (why might a normal test miss this?)

[Pytest parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html) can
turn the Module 4 table into tests.

The design plan doesn't settle raw bytes vs. validated model, so record your choice
as an ADR in `docs/decisions/` using `adr_template.md`.

## After you have a draft design

- [Deterministic hashing of Python data objects](https://death.andgravity.com/stable-hashing):
  a full walkthrough of a very similar problem. It gives away much of the answer, so
  try Module 5 first, then compare.

## Books

- *Hands-On Machine Learning* (Géron), Chapter 2, "Create a Test Set": uses a hash of
  each row's ID to keep a train/test split stable across runs. Same idea, different use.
- *AI Engineering* (Huyen), Chapter 5, on organizing and versioning prompts: the same
  need to know exactly which settings produced a result.
