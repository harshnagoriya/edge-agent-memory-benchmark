# Memory-Augmented LLM Agents at the Edge: A Survey of Memory Operations, Placement, and Resource Trade-Offs

Harsh Sanjaykumar Nagoriya

[Article PDF on the author’s research site](https://github.com/harshnagoriya/harshnagoriya.github.io/blob/73322edcddd217408ed204db5e137e48378f95ed/assets/papers/memory-augmented-llm-agents-2026.pdf) · [Version of record](https://doi.org/10.21863/jnis/2026.14.2.001)

## From a reference number to the evidence

Start with a reference number in the journal article. The [crosswalk](../evidence/references.csv) gives the key used in the [sources](../evidence/sources.csv), [mechanisms](../evidence/mechanisms.csv) and [measurements](../evidence/measurements.csv) tables. This matters for references 3 and 11, which both use the name MobileRAG for different systems.

| Paper | Repository |
| --- | --- |
| Page 3. Selection and extraction | [Protocol](../evidence/protocol.csv) and [53 screening decisions](../evidence/register.csv) |
| Page 7. Equations 2 and 3 | [Resident memory and KV calculation](../accounting.py) and [tests](../test_accounting.py) |
| Pages 9–10. Equations 4–7 | [Latency, energy, transfer and reuse calculations](../accounting.py) |
| Page 11. Invalidation while a replica is offline | [Coverage before and after acknowledgement](../results/summary.json) |

The evidence tables come from Supplement S1. The [216 scenarios](../results/scenarios.csv) use illustrative inputs chosen after publication. They do not measure physical devices.

[Return to the code and run instructions](../README.md) · [BibTeX](citation.bib) · [Repository citation](../CITATION.cff)
