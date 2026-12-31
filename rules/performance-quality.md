---
artifact_type: rule
name: performance-quality
version: 1.3.1
model: RULE_MODEL_V1
rule_prefix: PERF
scope: code paths whose work, latency, throughput, memory, storage or downstream load can grow with input or concurrency
recommended_scope: project
status: active
created_by: ai-cortex
lifecycle: living
created_at: 2026-09-11
---

# Rule: Performance Quality

## Scope

Applies to production request paths, batch jobs, queries, message consumers and resource-intensive libraries. It does not require premature optimization of bounded local code; it requires explicit bounds and evidence where cost can grow.

## Profiles and parameters

| Name | Kind | Provenance | Meaning |
| --- | --- | --- | --- |
| `high-volume-data` | profile | — | Input, result or retained data can exceed safe in-memory or single-query size |
| `concurrent-workload` | profile | — | Multiple requests or jobs contend for resources |
| `performance.budgets` | parameter | declared | Latency, throughput, memory, query-count or cost targets |
| `performance.load_model` | parameter | declared | Representative volume, concurrency and data distribution |

Provenance follows [rule-modeling](../specs/rule-modeling.md) §5.4: a project writes only the `declared` values.

## Rules

### PERF-001 — Work is bounded by explicit limits

| Field | Value |
| --- | --- |
| Level | `baseline` |
| Requirement | Work that grows with input, data size, retries or concurrency **MUST** have an explicit upper bound, pagination, backpressure or streaming strategy. |
| Applies when | A loop, query, queue, collection, recursion or fan-out is controlled by non-constant input. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Loop/query bounds, page size, queue capacity, recursion limit and cancellation behavior. |
| Pass condition | Worst-case work and retained data are finite and compatible with the execution context. |
| Not applicable when | The input is structurally bounded to a small constant. |
| Remediation | Add limits, pagination, streaming, admission control or backpressure. |
| Tool limits | Static inspection decides that a bound exists on a loop, query, queue or recursion. It cannot decide whether the bound's magnitude suits the load, nor whether an apparently unbounded input is already bounded upstream. A reviewer reads the bound against the load model. |

### PERF-002 — Repeated remote and storage work is eliminated

| Field | Value |
| --- | --- |
| Level | `baseline` |
| Requirement | A hot path **MUST NOT** perform N+1, duplicate or avoidably serial database, filesystem or network operations. |
| Applies when | A request or job performs I/O inside iteration or repeats an equivalent read/call. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Query/call trace, loop structure, ORM loading plan and request count. |
| Pass condition | Operations are batched, joined, cached with valid ownership, or proven necessary and bounded. |
| Not applicable when | The repeated count is a small fixed constant and batching would increase risk or cost. |
| Remediation | Batch, join, prefetch, parallelize safely or reuse the existing result. |
| Tool limits | A query trace or ORM log counts calls per request and shows their shape. It produces nothing without a representative workload to run against, and it cannot decide whether a repeated call is intentional — a cache-miss path or a fan-out that must run per item. A reviewer classifies the repeats. |

### PERF-003 — Algorithmic growth matches the load model

| Field | Value |
| --- | --- |
| Level | `profile:high-volume-data` |
| Requirement | Algorithmic time and space growth **MUST** remain within the declared load model and performance budget. |
| Applies when | Input cardinality can materially grow or a nested scan/sort/copy is introduced. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Complexity analysis, representative benchmark and the input-size distribution from `performance.load_model`. |
| Pass condition | Measured and asymptotic costs meet the largest supported representative input. |
| Not applicable when | Input is bounded to a documented small constant. |
| Remediation | Use a more appropriate data structure or algorithm, reduce copies, index access, or constrain input. |
| Tool limits | A benchmark decides the cost at the sizes it was run at. It cannot establish a complexity class from those points alone, and it cannot decide whether the load model it ran against is the distribution the system meets. A reviewer reads the analysis alongside the measurement. |

### PERF-004 — Large data is streamed or chunked

| Field | Value |
| --- | --- |
| Level | `profile:high-volume-data` |
| Requirement | Large or unbounded payloads and result sets **MUST** be streamed, paged or processed in bounded chunks rather than materialized repeatedly in memory. |
| Applies when | Data size can exceed the project's safe single-allocation or request limit. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Allocation behavior, serializer/query API, chunk size and memory benchmark. |
| Pass condition | Peak retained memory stays within budget as total data grows. |
| Not applicable when | The format or protocol guarantees a small maximum payload. |
| Remediation | Introduce streaming, cursor pagination, chunked processing or spill-to-disk with cleanup. |
| Tool limits | An allocation profile decides peak memory on the run it observed. It cannot decide the largest input the system will meet in service, which is what the item turns on. A reviewer supplies that bound. |

### PERF-005 — Concurrency is bounded and non-blocking where required

| Field | Value |
| --- | --- |
| Level | `profile:concurrent-workload` |
| Requirement | Concurrent work **MUST** have a bounded degree of parallelism and **MUST NOT** block an asynchronous execution resource on avoidable synchronous I/O or locks. |
| Applies when | The code creates tasks, threads, workers, goroutines or concurrent callbacks. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Worker/task creation, semaphore/pool limits, blocking calls, lock scope and contention profile. |
| Pass condition | Concurrency has a configured cap, cancellation and no avoidable blocking on the hot execution resource. |
| Not applicable when | Execution is intentionally single-threaded and bounded. |
| Remediation | Add a pool or semaphore, use asynchronous I/O, shrink lock scope or serialize the critical section. |
| Tool limits | Static inspection finds unbounded task creation and blocking calls on a path declared non-blocking. It cannot decide whether a lock's scope is the smallest correct one — narrowing it may break the invariant it protects — nor whether an observed contention profile is representative. A reviewer decides the scope. |

### PERF-006 — Caches have ownership and invalidation semantics

| Field | Value |
| --- | --- |
| Level | `baseline` |
| Requirement | A cache **MUST** declare its key, owner, freshness/invalidation rule, capacity bound and failure behavior. |
| Applies when | The change adds or changes cached data or memoization. |
| Default severity | `major` |
| Enforcement | `judgment` |
| Evidence | Cache API, key composition, TTL/invalidation events, size policy and fallback path. |
| Pass condition | Stale or cross-tenant reads are prevented, growth is bounded and cache failure preserves correctness. |
| Not applicable when | No cached state is introduced or changed. |
| Remediation | Define invalidation and capacity, include ownership dimensions in keys, and make fallback explicit. |
| Worked pass | The catalogue cache declares: key `sku` scoped by tenant, owned by the catalogue team, 60s TTL with explicit invalidation on price write, 10,000-entry bound, and on cache failure it reads through to the store. |
| Worked failure | A module-level dictionary keyed by SKU alone. It has no owner, no bound, no invalidation, and one tenant's price can be served to another. |

**Example: a shared dependency index**

- **Pass.** The data layer caches one index per open workspace, keyed by tenant, workspace and data revision. It drops the index on close and caps the cache at 32 MiB. It advances the revision on edits to records or links, even when the record count stays the same. The index expires when the next link becomes active or inactive. If the cache fails or the index exceeds the cap, the reader builds it from the current data and clock without caching it. A test edits a link in place, advances a controlled clock across an expiry and compares each result with a fresh build. A trace counts both builds and records inspected during reuse checks.
- **Failure.** The cache uses the record count as its only freshness check. Changing a link's destination or crossing its expiry leaves the count unchanged. The list still shows the old link when a fresh build would omit it.

### PERF-007 — Performance-sensitive changes carry representative evidence

| Field | Value |
| --- | --- |
| Level | `project:performance.budgets` |
| Requirement | A change affecting a declared performance budget **MUST** provide a reproducible measurement under the declared load model. |
| Applies when | The changed path is covered by `performance.budgets`. |
| Default severity | `minor` |
| Enforcement | `automated` |
| Evidence | Benchmark/load-test command, environment, data volume, concurrency and before/after results. |
| Pass condition | The result meets every applicable budget without shifting unacceptable cost to another resource. |
| Not applicable when | No declared budget or affected performance-sensitive path exists. |
| Remediation | Optimize or revise the design; change a budget only through the owning requirement or decision. |
| Verification | `adopter`. This repository has no benchmark suite and no declared performance budget, so it cannot host the population this item governs. An adopting project returns the three shapes as fixtures in the format `scripts/test-rule-scenarios.py` reads, under `tests/fixtures/`, through the pull-request process in `CONTRIBUTING.md`. |

**Example: timing a staged interaction**

An application sets budgets for two medians across runs: the longest main-thread stall per run and the time from opening a panel to the first successful edit. The benchmark repeats the same action before and after the change under the declared load. Each run starts at the opening click. In a fixed observation window it records the longest stall and the sum of stalls longer than the project's 100 ms reporting threshold. It also times the first input that changes each required field. The report compares the median of each measure across runs.

- **Pass.** The reproducible results meet both budgets. In one pair of runs, a single 300 ms stall before the change becomes two 160 ms stalls after it. The peak falls to 160 ms while the cumulative time rises from 300 ms to 320 ms. The project accepts that trade-off and the measurements show no unacceptable cost elsewhere.
- **Failure.** The median peak falls, but the median time to the first successful edit exceeds its budget.
- **Insufficient evidence.** A lower peak and a screenshot of the panel leave the time to a successful edit unknown.

**Contrast: a full rebuild.** A user requests a fresh index after replacing the dataset. Every link can change. The trace shows one build over the full dataset and the benchmark meets the applicable budgets under the declared load. The full scan is justified by the requested operation.

### PERF-008 — Resource ownership prevents accumulation

| Field | Value |
| --- | --- |
| Level | `baseline` |
| Requirement | Connections, streams, buffers, subscriptions, timers and temporary files **MUST** have bounded lifetimes and deterministic release on success, failure and cancellation paths. |
| Applies when | The scope acquires or retains a finite runtime resource. |
| Default severity | `major` |
| Enforcement | `tool-assisted` |
| Evidence | Acquire/release paths, context/disposal construct, cancellation and failure tests. |
| Pass condition | Every acquired resource is released exactly once on every terminal path and retained collections are bounded. |
| Not applicable when | No resource is acquired or retained. |
| Remediation | Use the language's scoped resource construct and add failure/cancellation cleanup. |
| Tool limits | Static inspection decides that an acquire has a matching release on the normal path. It cannot decide whether every failure, early-return and cancellation path reaches that release, where control flow leaves the function by routes the tool does not enumerate. A reviewer walks the failure paths. |

## Severity and gate policy

Bounded-work, amplification, complexity, memory, concurrency, cache-correctness and resource-release defects are `major`: they degrade or break production under real load.

Escalate to `critical` when the unbounded work can exhaust a shared resource and take the service down, or when a cache defect can serve one tenant's data to another.

A missing reproducible measurement is `minor`. The change may be perfectly fast; what is absent is the proof. Measurement ideas with no demonstrated defect are suggestions.

## Waivers

A budget waiver must name the affected target, measured result, business impact, owner and expiry. “No benchmark environment” is an evidence limitation, not a pass and not a permanent waiver.

## References

- [Classic software engineering sources](../docs/references/software-engineering-classics.md) — source hierarchy and applicability boundaries
- [Introduction to Algorithms, Fourth Edition](https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/) — rigorous time/space analysis; informs PERF-003
- [Algorithms, Fourth Edition](https://algs4.cs.princeton.edu/home/) — practical data structures and empirical comparison; informs PERF-003 and PERF-007
- [Programming Pearls, Second Edition](https://www.informit.com/store/programming-pearls-9780134498041) — cost models, estimation, testing and timing; informs PERF-001, PERF-003 and PERF-007
- [Computer Systems: A Programmer's Perspective, Third Edition](https://csapp.cs.cmu.edu/) — memory hierarchy, I/O, concurrency and performance measurement; informs PERF-003, PERF-005 and PERF-008
- [Google engineering practices: small changes](https://google.github.io/eng-practices/review/developer/small-cls.html)
- [Microsoft transient fault handling](https://learn.microsoft.com/en-us/azure/architecture/best-practices/transient-faults)
- [Rule Modeling Schema](../specs/rule-modeling.md)
