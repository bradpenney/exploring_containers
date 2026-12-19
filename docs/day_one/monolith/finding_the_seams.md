---
date: "2026-07-14 10:45"
title: "How to Scope a Microservice: 4 Signals to Check"
description: "Four signals for judging whether part of a monolith is a real service boundary or only a folder, and the distributed monolith that results from splitting along the wrong one."
---

# Finding the Seams: How to Scope a Microservice

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Breaking Up a Monolith](why_it_has_to_move.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-source-fork: __Breaking Up a Monolith__ — step 2 of 4

        ---

        ← [Why the Monolith Has to Move](why_it_has_to_move.md) · **you are here** · [Containerizing the First Slice](first_slice.md) →

        [Start the deep dive →](why_it_has_to_move.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

A monolith's codebase appears full of services: a folder called `billing`, a package called `notifications`, a module called `reporting`. The division looks half done already. But a folder boundary was drawn for convenience while writing code, and a service boundary has to hold up under data, deployment and failure, which most folder boundaries don't.

The four signals below are a working heuristic for telling the two apart, drawn from the design ideas in this article's Further Reading rather than a formal method. The first carries the most weight.

<figure markdown>
![Testing a candidate seam, a folder or a module. Signal 1: does it own its own data? No, it queries other modules' tables: distributed-monolith risk, so refactor to events first. Yes: does it clear at least one more signal, change ownership, failure isolation or load shape? Yes: a real seam, a candidate for the first slice. No: leave it in the monolith, for now.](../../images/finding_the_seams/seam_test.svg){ width="900" }
<figcaption>Data ownership first; without it, nothing else matters.</figcaption>
</figure>

## Four Signals That Tell You a Seam Is Real

### 1. Data Ownership

Ask: if this piece became its own service, would it need to read another service's database tables directly to do its job? If so, it isn't a seam yet. It's two things sharing one database, and splitting them into separate deployables adds network calls without separating anything.

**Real seam:** a notifications module that owns its own delivery log and subscription preferences, and only ever *receives* events from the rest of the app. It never reaches back into `orders` or `users` tables directly.

**Not yet a seam:** a "reporting" module that joins `orders`, `inventory` and `users` in SQL queries to build a dashboard. Splitting it off means either copying that data into its own store (real work, not a Dockerfile change) or leaving it permanently dependent on direct access to three other services' data.

### 2. Change Frequency and Ownership

Ask: does this piece change on its own schedule, by its own team, or always alongside the same other pieces, by the same people? Code that always ships together gains nothing from separate deployment, only the work of coordinating the deployments.

**Real seam:** the checkout flow, owned by one team, that changes weekly for pricing and promotion logic, while the user-profile module, owned by a different team, changes maybe twice a year.

**Not yet a seam:** two modules that are always touched in the same pull requests, by the same two developers, because they were never really separate concerns to begin with.

### 3. Failure Isolation

Ask: if this piece crashes or hangs, does it take down something unrelated to it? Incident history usually answers this better than reasoning does.

**Real seam:** a nightly bulk-export job that runs in the same process as the web application, and once ran out of memory and took the whole site down with it. That incident is concrete evidence the job needs its own failure boundary.

**Not yet established:** two pieces that have never failed independently because nobody has tested them. The absence of an incident isn't evidence of isolation; a deliberate test, such as stopping one piece's dependency in a staging environment, is.

### 4. Load Shape

Ask: does this piece need to scale differently from the rest of the app, with different traffic or a different resource profile (CPU-heavy or memory-heavy, bursty or steady)? If the whole monolith scales together without trouble today, there's no scaling argument for splitting it yet.

**Real seam:** image or video processing that spikes hard and briefly, sitting inside an otherwise steady, low-CPU web application. Scaling the whole monolith to handle those spikes wastes resources on the parts that never needed it.

!!! tip "It's About Coherence, Not a Magic Number"
    No core count or memory size marks a service as properly sized. A well-scoped service can be resource-hungry (a video transcoder using 32 cores is still one coherent thing), and a monolith can be light and still a monolith (a modest app on 2 cores can still be one process doing five unrelated jobs). What matters is whether the resource profile is *coherent*, one workload's shape, or a *mismatched bundle*: a batch job's memory spikes inside an API's steady request load, sharing one container because nobody separated them. Coherent and heavy is fine; mismatched and light is still a signal.

## The Trap: Cutting Along Code Convenience

The boundary that's easiest to see in the code (a folder, a package, a class hierarchy) often isn't a real one. Split along a boundary that fails the signals above and the result is a **distributed monolith**: services deployed and scaled separately on paper that still share a database, still change together and still fail together, and now also call each other over the network. That's worse than the original monolith: the coupling remains, with network latency, network failures and more to operate added on top.

!!! warning "Check Data Ownership First"
    The distributed monolith is a well-described failure pattern (Sam Newman's book in Further Reading discusses it), and the usual cause is splitting along a visible code boundary without checking data ownership. If a proposed split fails the first signal, the other three rarely rescue it.

## Scoring a Candidate Seam

Before committing to split a piece off, check it against all four signals:

<div class="grid cards two-col" markdown>

-   :material-database: **Data Ownership**

    ---

    Can it own its data and only communicate through events or an API, never a direct query into someone else's tables?

-   :material-account-group: **Change Ownership**

    ---

    Does it change on a different cadence, by a different team, than the rest of the monolith?

-   :material-shield-alert: **Failure Isolation**

    ---

    Has it already caused (or could it plausibly cause) a failure that has nothing to do with its own function?

-   :material-chart-line: **Load Shape**

    ---

    Does it have a genuinely different resource or traffic profile than the rest of the app?

</div>

A piece that passes data ownership and at least one other signal is a strong candidate; one whose only qualification is its own folder is not. [Containerizing the First Slice](first_slice.md) starts from the strongest candidate, not the most visible one.

## Practice Exercises

??? question "Exercise 1: Score a Candidate"
    A monolith has an `email_sender` module. It owns no database tables of its own: every email it sends is triggered by reading rows directly out of the `orders` and `users` tables to decide what to send and to whom. It's touched in nearly every pull request that changes order logic. Score it against the four signals. Is it a real seam?

    ??? tip "Solution"
        **Data ownership: fails.** It reads other modules' tables directly instead of owning its data or receiving events. **Change ownership: fails.** It changes with the order logic, not on its own schedule. Whatever failure isolation and load shape show, failing data ownership decides it: splitting it off today would produce a distributed monolith, a separate deployable that still needs direct access to two other services' data to work.

??? question "Exercise 2: Redesign Before Splitting"
    Using the same `email_sender` module, describe the smallest change that would make it a real seam, without yet actually splitting it into a separate service.

    ??? tip "Solution"
        Change it from *pulling* data with direct queries to *reacting* to events: the order logic publishes an "order placed" event carrying the data `email_sender` needs, and `email_sender` only consumes those events, never querying `orders` or `users`. Inside the monolith, that can start as an in-process function call or queue; the point is that the data arrives with the event. That one change turns a failing data-ownership signal into a passing one, and only after it is the module ready to become its own deployable. The seam has to exist in the design before it can exist as a separate container.

## Quick Recap

| Signal | Question | Red Flag |
|---|---|---|
| **Data ownership** | Can it own its own data? | Needs direct queries into another module's tables |
| **Change ownership** | Different team, different cadence? | Always modified in the same PRs as other modules |
| **Failure isolation** | Does its failure stay contained? | A crash here has already taken down something unrelated |
| **Load shape** | Different scaling needs? | Scales identically to the rest of the app, always |

## What's Next

[Containerizing the First Slice](first_slice.md) takes a candidate that passes data ownership and one other signal, and moves it into its own container.

## Further Reading

### Deep Dives

- [Martin Fowler: MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html) — why starting with a monolith and splitting deliberately usually beats designing microservices from scratch
- [Martin Fowler: Bounded Context](https://martinfowler.com/bliki/BoundedContext.html) — the domain-driven-design idea underneath "data ownership" as a signal
- [Sam Newman: *Monolith to Microservices*](https://samnewman.io/books/monolith-to-microservices/) — a book of patterns for this decision, including the distributed monolith; the four signals here are a starting point

### Related Articles

- [Why the Monolith Has to Move](why_it_has_to_move.md) — why containerizing the whole thing first is a legitimate checkpoint before this decision
- [Day One Overview](../overview.md) — see both Day One pathways
