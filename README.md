# Memory-augmented agents at the edge

[![Verify research artifacts](https://github.com/harshnagoriya/edge-agent-memory-benchmark/actions/workflows/verify.yml/badge.svg)](https://github.com/harshnagoriya/edge-agent-memory-benchmark/actions/workflows/verify.yml)

[**Read the PDF**](https://github.com/harshnagoriya/harshnagoriya.github.io/blob/73322edcddd217408ed204db5e137e48378f95ed/assets/papers/memory-augmented-llm-agents-2026.pdf) · [Journal record](https://www.publishingindia.com/archive/jnis/memory-augmented-llm-agents-at-the-edge-a-survey-of-memory-operations-placement-and-resource-trade-offs) · [DOI](https://doi.org/10.21863/jnis/2026.14.2.001) · [BibTeX](paper/citation.bib) · [Paper and code](paper/README.md)

How much memory does a longer context need? What happens to invalidation coverage when a cloud replica goes offline? This companion to [Memory-Augmented LLM Agents at the Edge](https://doi.org/10.21863/jnis/2026.14.2.001) includes the review evidence and runnable calculations for both questions.

Harsh Sanjaykumar Nagoriya, *Journal of Network and Information Security* 14(2), 1–17 (2026).

## Run the checks

Use CPython 3.12 from the repository root. The scripts use only the standard library and run offline.

```sh
python3 -m unittest -v
python3 reproduce.py
git diff --exit-code -- results
```

[summary.json](results/summary.json) contains the counts and worked examples. [scenarios.csv](results/scenarios.csv) contains 216 new analytical scenarios. No device measurements or model runs were made for this repository.

## Follow a paper through the review

Look up a bibliography number in [references.csv](evidence/references.csv), then use the key across the tables. For example, reference 11 uses the key **mobilerag**. Reference 3 is a different MobileRAG study with the key **mobileragagent**.

| Data from Supplement S1 | What it records |
| --- | --- |
| [Protocol](evidence/protocol.csv) | Eligibility, search limits, missing values and version policy |
| [Register](evidence/register.csv) | 53 candidates with 46 retained and seven excluded |
| [Sources](evidence/sources.csv) | Version, bibliographic details, access depth and role |
| [Mechanisms](evidence/mechanisms.csv) | Representation, operations, location and limits |
| [Measurements](evidence/measurements.csv) | Model, hardware, resource figures and evidence locators |
| [Queries](evidence/queries.csv) | Six verification queries recorded on September 29, 2026 |
| [Numerical audit](evidence/numerical_audit.csv) | Five extracted comparisons and two worked examples keyed as survey |

These seven UTF-8 CSVs preserve the worksheet values from Supplement_S1.xlsx. Formatting and workbook metadata are omitted. The source workbook SHA-256 is `ff59622d60572514d5cf44f20703df7341c5aa7d1175948de4bc6d59ebd8a122`. The reference-number crosswalk, Python code and generated outputs were added after publication. The source PDFs are excluded. No per-paper hash manifest was present among the seven worksheets.

The review used one AI-assisted screening and coding process. The 53 candidates represent the retained register of decisions. Total search hits and the full original query sequence were not preserved. There were 13 deep extractions, 32 focused full-text inspections and one abstract-only record. NE means a value was not extracted or established. NR means the inspected material did not report it. Neither is a zero. The audit checks joins, counts and identifiers. It does not re-evaluate the cited papers or reproduce their performance measurements.

## Calculations and assumptions

[accounting.py](accounting.py) implements equations 2–7 and the coverage calculation in Section VII-D.

- A conventional full KV tensor for one sequence with 32 layers, eight KV heads, 128 dimensions, two bytes per scalar and 4,096 tokens takes 512 MiB. An extra 1,024 tokens add 128 MiB before metadata.
- Two acknowledgements out of three affected copies give 2/3 coverage while the cloud is disconnected. Reconnection and acknowledgement bring it to 3/3. This fraction alone cannot establish answer correctness.
- Reuse must save strictly more than build and refresh costs. At costs of 80 and 20 units with 10 saved per read, the first saving occurs on read 11 if quality is acceptable.

[reproduce.py](reproduce.py) varies six token counts, three batch sizes, two scalar widths, two index placements and three memory budgets. The sweep uses hypothetical inputs. A retrieval phase and a reader phase each include 1,408 MiB of weights, 64 MiB of resident records, 32 MiB of tools and 192 MiB of other allocations. The reader holds the KV cache and 128 MiB of activations. Retrieval uses 48 MiB of activations and either 384 or 16 MiB of local index memory. The reader retains 16 MiB of index memory. Peak residency takes the larger simultaneous total. Persistent storage is outside this calculation.

The latency model overlaps policy checks with retrieval. Device energy and traffic use fixed assumptions in the script. A row with fits_memory equal to 1 only satisfies its memory budget. The grid cannot determine the best deployment without measured quality, contention, power and end-to-end timings.

Cite the article DOI and the commit hash. [SHA256SUMS](SHA256SUMS) covers all distributed files other than itself.
