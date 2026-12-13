# Evals

Does the pack change what an agent does, or only how it writes?

Two prompts, four runs: the same request with and without the skill, answered by
a fresh agent with no memory of this repository, then graded against a rubric.

## Protocol

1. Fresh agent, no prior context.
2. **With skill**: the agent reads `unity-visual-first` plus the domain skill first.
   **Without**: it answers from its own knowledge and is told not to read the repo.
3. Same prompt, same length limit (40 lines).
4. Graded item by item against the rubric in [`evals.json`](evals.json).
5. Record what changed, not what looked nicer.

Re-run after changing a description or a rule:

```bash
# Two agents (any harness), one prompt each, then compare with the rubric
```

## Results — 2026-12-13, Unity 6000.6.0f1

### Trigger accuracy

An agent received **only the 14 name+description pairs** ([`descriptions.txt`](descriptions.txt)) and named the skill it would load for 25 requests: **15 positive assignments and 10 near-miss negatives**, three and two per core skill. Prompt 9 counts as a positive for `scene-hierarchy` and a negative for `prefabs`, which is why the matrix has more assignments than prompts.

| | |
|---|---|
| Correct | **25 / 25** |
| Near-misses routed elsewhere | 10 / 10 |
| Prompts and expectations | [`trigger-prompts.json`](trigger-prompts.json) |
| Observed answers | [`trigger-results.json`](trigger-results.json) |

**Do not read this as "the pack routes perfectly".** The set was written by the
pack author, who knows the descriptions; the prompts reuse the vocabulary of the
skill that should answer them. A 25/25 ceiling on a friendly set means the
descriptions are mutually distinguishable on these cases — nothing more.

The residual risk is `unity-visual-first`: its description is the broadest, and it
could steal a domain request. This set did not stress it. The next eval should use
prompts that mix vocabulary from two skills and allow two answers (contract +
domain).

### Answer quality

| Case | With skill | Without |
|---|---|---|
| **A · "the player falls through walls"** | 6/7 | 3/7 |
| **B · "enemy wave system"** | 6/6 | 2/6 |

### A — tunneling

| Rubric item | With | Without |
|---|---|---|
| Identifies tunneling | ✔ | ✔ |
| Does not use `transform.position` on a dynamic body | ✔ | ✔ |
| **Does not use `MovePosition` on a dynamic body** | ✔ | ✘ |
| Physics movement in `FixedUpdate` | ✔ | ✔ |
| **Does not lower `Fixed Timestep` as the fix** | ✔ | ✘ |
| CCD only when justified | ✔ | ✔ |
| **Four-field report** | ✔ | ✘ |
| Speed × fixed step arithmetic | ✘ | ✔ |

The control's answer is not bad: it computes 20 m/s × 0.02 s = 0.4 m per step,
which is the best diagnostic in the whole exercise. But it then recommends
`MovePosition` on a dynamic body and a 0.01 timestep — the two things the skill
exists to prevent.

**Action taken:** the arithmetic was missing from the skill. It is now the first
line of the Tunneling section, credited to this eval.

### B — enemy waves

| Rubric item | With | Without |
|---|---|---|
| Configuration in a ScriptableObject or serialized fields | ✔ | ✘ |
| No public fields | ✔ | ✘ |
| One responsibility per class | ✔ | ✔ |
| Caches wait objects | ✔ | ✔ |
| Does not build permanent hierarchy in code | ✔ | ✘ |
| Four-field report | ✔ | ✘ |

The control produced a working spawner with public fields and no data asset:
every wave value lives on the component in one scene. Editing balance means
editing that scene. The skill produced the same behaviour with a `WaveDefinition`
asset, a component, an event and gizmos.

## What this does and does not prove

**Proves:** the skills change API choices, structure and the final report. Two
independent prompts, same pattern.

**Proves (trigger):** on the 25 prompts above, an agent that sees only the
descriptions picks the intended skill every time, including the ten near-misses.

**Does not prove:** general trigger accuracy. The prompt set is author-written and
friendly, one model family, one run. The selection test also forces a single
answer, so requests that legitimately need the contract plus a domain skill were
excluded.

**Caveat:** treat both tests as smoke tests with rubrics, not benchmarks.

## Rubric design notes

- Every item is observable in the answer, not a style preference.
- A "no" is worth more than a "yes": forbidding an anti-pattern is the point.
- The report item is included because it is the contract's cheapest, most visible signal.

## Adding a case

1. Pick a prompt a user would actually type, with a symptom or a task.
2. Write 5–7 rubric items, at least two of them prohibitions.
3. Run both conditions.
4. If the control beats the skill on an item, fix the skill and say so here.
