---
date: "2026-07-14 10:30"
title: "Why the Monolith Has to Move Off VMs"
description: "Why 'get the monolith off VMs' is two separate requests, what containerizing it unchanged solves and what it leaves untouched, and how to tell which request you have."
---

# Why the Monolith Has to Move

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Breaking Up a Monolith](why_it_has_to_move.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-source-fork: __Breaking Up a Monolith__ — step 1 of 4

        ---

        ← *(first step)* · **you are here** · [Finding the Seams: How to Scope a Microservice](finding_the_seams.md) →

        [Start the deep dive →](why_it_has_to_move.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

!!! tip "Prerequisites"
    This path builds on [What Is a Container, Really?](../what_is_a_container.md), and assumes `docker` or `podman` works ([Getting Docker Running on Your Machine](../getting_docker_running.md)).

The instruction to move a monolith off virtual machines (VMs) usually arrives without a design: a platform team or a management decision sets a deadline, and "containerize it" is left to whoever owns the application.

A **monolith** is one application that does everything (the web frontend, the API, the business logic, the batch jobs), built and deployed as a single unit and running as one process, or as several identical copies of it for redundancy. Codebases get there naturally when a small team ships for years without drawing internal boundaries, and it isn't a flaw in itself. It becomes a problem only when the organization needs something a single unit can't give.

"Get off the VMs" and "break it into services" sound like one request and are two. The first can be met without touching the second, and telling them apart early avoids taking on the harder problem when only the easier one was asked for.

<figure markdown>
![The mandate to get the monolith off VMs splits into two problems. Problem 1, leaving the VMs, with their patching, provisioning and drift, is solved today by containerizing the monolith as-is. Problem 2, independent scaling, deploys and blast radius, requires finding real seams first, the subject of the next article.](../../images/why_it_has_to_move/two_problems.svg){ width="900" }
<figcaption>Containerizing solves the first problem on its own; the second needs seams.</figcaption>
</figure>

## What "Get Off the VMs" Actually Means

The reasons behind this request are rarely about the monolith's code. They're usually about what VMs cost to operate:

- **Every VM is a whole operating system to patch, monitor and keep running**, multiplied across development, staging and production, and again across the copies kept for redundancy.
- **VMs are slow to provision and slow to replace.** Standing up a new one means booting an OS; a container starts in the time it takes to start a process, which is the whole point of [what makes a container different from a VM](../what_is_a_container.md#two-ways-to-isolate-a-program).
- **"It works on this VM" is a recurring failure.** VMs built the same way drift apart as each is changed by hand, and the differences surface as production incidents. A single versioned image is identical wherever it runs.
- **Whatever comes next (a platform, an orchestrator, a cloud provider's managed compute) expects a container as the unit of deployment**, not a VM image.

None of these reasons require the monolith to *become* several services. They're satisfied the moment the monolith runs as a container instead of a VM.

## The Tempting Shortcut (Which Is Also a Legitimate First Step)

The whole monolith, every module and dependency unchanged, can be containerized as one image. For a Java application packaged as a single `.jar` file:

``` dockerfile title="Dockerfile: the Whole Monolith, Unchanged"
FROM eclipse-temurin:25-jre
WORKDIR /app
COPY monolith.jar .
RUN useradd --system --no-create-home app
USER app
CMD ["java", "-jar", "monolith.jar"]
```

`eclipse-temurin` is the Docker Official Image for Java, here the Java 25 runtime; `USER app` keeps the monolith from running as root, as in [Writing Your First Dockerfile](../app/first_dockerfile.md).

This satisfies "the app runs in a container, not on a VM", and it's a useful checkpoint rather than a cheat. It shows whether the app depends on its VM in hidden ways: an OS package installed by hand, a file at a fixed path, a scheduled job that assumed it was alone on the machine. Finding those *before* splitting anything means debugging one change at a time instead of two.

## What This First Step Doesn't Buy You

A monolith in one container is still a monolith. A one-line change anywhere still means redeploying all of it. It still scales as one unit: if only the reporting feature is under load, the whole application has to be scaled to serve it. A bug in one module can still take down everything in the same process. The usual reasons for wanting microservices (deploying parts independently, scaling them independently, limiting the damage a failure can do, which is often called its *blast radius*) don't arrive with this step. They arrive only once there are separate pieces to deploy and scale.

That's a separate and harder problem, and more Dockerfiles don't solve it. It's solved by finding where the monolith can genuinely be divided, which isn't necessarily where its folder structure suggests, and that's the subject of the next article.

## Practice Exercises

??? question "Exercise 1: Sort the Justification"
    A manager says: "We need to containerize the monolith so we can scale checkout independently during sales events." Is containerizing the whole monolith as one container enough? Why or why not?

    ??? tip "Solution"
        No. Containerizing the whole thing gets it off VMs and makes it a versioned image, but it's still one process, so scaling it scales everything, checkout included. Scaling checkout alone needs checkout to be its own deployable unit, separated at a real boundary in the code. This request needs the monolith divided, not only containerized.

??? question "Exercise 2: Recognize a Satisfied Requirement"
    A different request: "Security wants everything off VMs by the end of the quarter, because the VM patching backlog is a compliance finding." Does containerizing the whole monolith as one container satisfy this one?

    ??? tip "Solution"
        Yes, with one condition. The finding is about how the application is run, not how its code is structured, so one container holding the whole monolith removes the VM and its separately patched operating system. The host that runs containers is still patched, but by whoever owns the platform, once for many applications. Patching doesn't disappear, though: the image carries its own operating system packages, from the `eclipse-temurin` base, and those are patched by rebuilding the image on the updated base and redeploying it. The condition is that someone owns that rebuild, ideally on a schedule and whenever a vulnerability scan flags the base. With that in place, containerizing as-is is the whole solution here, not a stepping stone.

## Quick Recap

| Question Being Asked | Does "Containerize It As-Is" Answer It? |
|---|---|
| "Get off VMs" (patching, provisioning, drift) | Yes, if the image is rebuilt to pick up base-image patches |
| "Standardize how we deploy" | Yes |
| "Scale piece X independently of piece Y" | No — requires actual decomposition |
| "Reduce blast radius of a bug in one module" | No — requires actual decomposition |
| "Let separate teams own and deploy separate pieces" | No — requires actual decomposition |

## What's Next

When the request includes independent scaling, deployment or ownership, [Finding the Seams: How to Scope a Microservice](finding_the_seams.md) covers where a monolith can be divided.

## Further Reading

### Related Articles

- [What Is a Container, Really?](../what_is_a_container.md) — why a container starts fast and a VM doesn't
- [Day One Overview](../overview.md) — see both Day One pathways
