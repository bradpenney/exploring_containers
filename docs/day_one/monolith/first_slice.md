---
date: "2026-07-14 11:00"
title: "How to Containerize Your First Microservice Slice"
description: "Move one validated piece of a monolith into its own container, run it beside the monolith, secure the calls between them, and prove it behaves the same before cutting over."
---

# Containerizing the First Slice

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Breaking Up a Monolith](why_it_has_to_move.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-source-fork: __Breaking Up a Monolith__ — step 3 of 4

        ---

        ← [Finding the Seams: How to Scope a Microservice](finding_the_seams.md) · **you are here** · [Living With a Partial Migration](living_with_partial_migration.md) →

        [Start the deep dive →](why_it_has_to_move.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

The starting point is a piece that passed data ownership and at least one other signal: say a notifications module like the `email_sender` from the [previous article's exercise](finding_the_seams.md#practice-exercises), changed to consume events instead of querying other modules' tables. It still lives in the monolith's codebase and runs in the monolith's process. The first slice shows it doesn't have to.

The aim is to run **one piece on its own, next to the unchanged monolith**, and confirm the approach works before the rest of the application depends on it.

## Give the Slice an Interface

To run on its own, the slice needs an explicit way in and out that doesn't assume a shared process, memory or database connection. There are two main options:

- **Events:** the monolith publishes events (to a message queue, or a log the slice reads), and the slice consumes them and acts on its own. This is the looser coupling, the one [Finding the Seams](finding_the_seams.md) pointed toward.
- **A synchronous API call:** the monolith calls the slice over HTTP when it needs something done. It's simpler to build first, but adds a runtime dependency: if the slice is down, the call fails, where a queue would have held the event until the slice returned.

Neither is always right. A message queue that doesn't exist yet is real infrastructure work, and a synchronous call can be a reasonable first version, as long as it's understood as a step. What matters is choosing deliberately.

Either way, the slice is now a network service, so it has to check who's calling. Inside the monolith, only the monolith's own code could reach the notifications logic; once it's a container, anything that can reach its port can ask it to send email. So the slice should accept requests or events only from the monolith, proven by a credential: a token the monolith sends with each call, supplied to both as a [secret](../app/build_and_run.md#passing-in-what-the-image-shouldnt-contain), or mutual TLS (mTLS), where each side presents a certificate. And its port shouldn't be published beyond the network the monolith uses to reach it.

## Write the Dockerfile for Just This Piece

The mechanics are those of [Writing Your First Dockerfile](../app/first_dockerfile.md): the same instructions, the same non-root user, the same dependencies-before-code order, applied only to the files the slice needs.

``` dockerfile title="Dockerfile: the Extracted Notifications Slice" linenums="1"
FROM python:3.14-slim

WORKDIR /app

COPY notifications/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY notifications/ .

RUN useradd --create-home appuser
USER appuser

CMD ["python", "consumer.py"]
```

If the slice still lives in the monolith's repository, the build context should be limited to what it needs; otherwise the whole monolith's source is sent to every build. A [`.dockerignore`](../app/first_dockerfile.md#keep-the-build-context-small) does that, or so does running the build from the subdirectory (`docker build -f Dockerfile notifications/`, with the `COPY` paths adjusted).

## Run It Beside the Monolith, Not Instead Of It

Here the monolith path differs from the single-app path: nothing is replaced yet. The monolith keeps running as it did in [Why the Monolith Has to Move](why_it_has_to_move.md), and the new container runs alongside it at its own address:

<figure markdown>
![The first slice beside the monolith. Users still reach the monolith, which still serves everything with its old notifications code intact. It publishes events or calls the API of the new notifications slice, which runs in its own image and container. The slice takes over the responsibility only after parity is proven.](../../images/first_slice/beside.svg){ width="900" }
<figcaption>Parallel first, cut-over second.</figcaption>
</figure>

For the monolith to call the slice by name, both containers join a user-defined network, on which container names resolve as hostnames:

⚠️ **Caution (Creates a Network and a Container):**

``` bash title="Run the Slice on a Shared Network"
docker network create migration                                   # (1)!
docker network connect migration monolith                         # (2)!
docker run -d --name notifications --network migration \
  --secret notify_token notifications-slice:0.1                   # (3)!
```

1. A private network for the containers in the migration.
2. Attaches the already running monolith container to it.
3. The slice joins the same network, with no `-p`: only containers on `migration` can reach it, at `http://notifications:8080` if it listens on 8080. `--secret` is the Podman form from [Building and Running Your Image](../app/build_and_run.md#passing-in-what-the-image-shouldnt-contain); with Docker, mount the token file instead.

✅ **Safe (Read-Only, Checking Both Are Up):**

``` bash title="Confirm Both Are Running"
docker ps
# CONTAINER ID   IMAGE                    STATUS         NAMES
# 3a4b5c6d7e8f   monolith:2.4             Up 2 hours     monolith
# 9f8e7d6c5b4a   notifications-slice:0.1  Up 3 minutes   notifications
```

The monolith still handles everything, including the notifications logic not yet cut over. The new container runs and responds, but nothing in production depends on it until that responsibility is deliberately moved. This is the [strangler fig pattern](https://martinfowler.com/bliki/StranglerFigApplication.html) on a small scale, named after a vine that grows around a tree: the new piece grows next to the old system and takes over one responsibility at a time, and the monolith shrinks only as pieces are handed off and verified.

## Prove Parity Before You Cut Over

A running container isn't the test. The test is that the slice does what the code it replaces did, for the same inputs. Before redirecting real traffic or events to it:

- Run the old code path (inside the monolith) and the new slice on the same input, and compare the output.
- Check timing: a function call inside a process and a network call to a container differ in latency and in how they fail, even when the logic is identical.
- Stop the slice and see what the monolith does: does it carry on, or hang on something it never depended on before?
- Call the slice without the credential and confirm it refuses.

## Watch Out For

Three mistakes undo most first slices:

- **Cutting over before proving parity.** A running container is a successful build, not proof of behavior, and the two are easy to confuse under a deadline.
- **Extracting more than one slice at once.** A first slice is meant to be an isolated, reversible experiment. Two at once means two sets of new failures, with no clean way to tell which caused an incident.
- **Leaving both code paths running.** After cutover, the old path should be switched off but kept, behind a configuration switch, so it can be switched back (Exercise 2 shows why). What causes trouble is both paths *active*: two systems sending the same emails, or sharing state inconsistently. Delete the old path once the new one has run in production long enough to trust.

## Practice Exercises

??? question "Exercise 1: Choose the Coupling"
    The notifications slice needs to know when an order ships, so it can send a shipping confirmation email. The monolith doesn't currently publish any events; there's no message queue in place. Is a synchronous API call from the monolith to the new slice a reasonable first version here, or a mistake?

    ??? tip "Solution"
        Reasonable, with the costs accepted knowingly. Building a message queue from nothing to extract one slice may not be justified yet, so a synchronous call (the monolith calls the slice's `/notify` endpoint when an order ships) is a fair first version. Two things come with it. The call needs a short timeout and a failure path that doesn't block shipping the order, such as recording the email to retry later, because checkout can't hang on an unreachable email service. And `/notify` must require the monolith's credential, or anything on the network could send email as the company.

??? question "Exercise 2: Decide the Rollback"
    Shipping-confirmation emails have been cut over to the new slice. Two days later, a bug causes some emails to be missed. What does keeping the monolith's original notification code, switched off but present, buy here?

    ??? tip "Solution"
        A fast, low-risk rollback: switch the trigger back to the monolith's original code while the slice is fixed, instead of fixing a production bug while the only working system is the broken one. That's why "extract, verify, then delete the old path" beats "extract and delete at once". The old path stops being useful once the new one has earned confidence in production, and not before.

## Quick Recap

| Step | What Changes |
|---|---|
| Give the slice an interface | Events or a synchronous call, chosen deliberately, and authenticated |
| Write the Dockerfile | Same mechanics as [Your First Dockerfile](../app/first_dockerfile.md), limited to this slice |
| Run it beside the monolith | On a shared network, unpublished; nothing depends on it yet |
| Prove parity | Same behavior, timing and failure handling before real traffic moves |
| Cut over | Only after parity, with the old path switched off but kept for rollback |

## What's Next

[Living With a Partial Migration](living_with_partial_migration.md) covers running a monolith and a growing set of extracted services together, safely, for as long as that lasts.

## Further Reading

### Deep Dives

- [Martin Fowler: StranglerFigApplication](https://martinfowler.com/bliki/StranglerFigApplication.html) — the incremental-replacement pattern this article's approach is built on
- [Docker: Networking overview](https://docs.docker.com/engine/network/) — user-defined networks and name resolution between containers

### Related Articles

- [Writing Your First Dockerfile](../app/first_dockerfile.md) — the Dockerfile mechanics this article assumes and builds on
- [Finding the Seams](finding_the_seams.md) — how the slice extracted here was chosen
- [Day One Overview](../overview.md) — see both Day One pathways
