---
date: "2026-07-14 09:00"
title: "Day One: Your App Has to Become a Container - Overview"
description: "Two paths into containerization for developers: containerizing a single app for the first time, or breaking a monolith out of VMs. Start here."
---

# Day One: Your App Has to Become a Container

Containerizing an app usually starts with someone else's decision: a platform team that only runs containers, or a deadline to move off virtual machines (VMs). Either way, the app has to be packaged as a container image before anything else can happen.

Day One covers that first step: what a container is, getting the tools working, and then one of two paths. For a single app, the path ends with an image built, running, debugged and shared through a registry. For a monolith, it ends with the first piece moved out and running beside the rest.

<figure markdown>
![The Day One route. Everyone reads What Is a Container, Really? and Getting Docker Running. Then the path splits: if you own one app, Containerizing a Single App, covering the Dockerfile, build and run, debugging and sharing; if you own a monolith, Breaking Up a Monolith, covering why, seams, the first slice and the mixed state. Both paths end with the app running in containers.](../images/day_one_overview/two_paths.svg){ width="900" }
<figcaption>Two shared steps, then the path that matches what you own.</figcaption>
</figure>

---

## Why You're Here

=== ":material-application: I Have One App to Containerize"

    A web app, an API, or a script that processes data on a schedule now needs to run as a container, so a team, a CI (continuous integration) pipeline or a platform can run it.

    - The code is already understood; the new part is the packaging
    - The end state is one Dockerfile, one image, one container
    - **[Containerizing a Single App](#containerizing-a-single-app) covers this path.**

=== ":material-office-building: I Have a Monolith That Has to Leave VMs"

    One large application, written in-house or inherited, has been told it can no longer live on a VM. That decision usually carries an unstated second one: the application should start becoming more than one thing.

    - The hard part is deciding where the boundaries (the seams) are; the Docker syntax is the easy part
    - The whole application gets containerized before anything is split off, then pieces come out one at a time
    - **[Breaking Up a Monolith](#breaking-up-a-monolith) covers this path.**

---

## What Is a Container, Really?

Both paths start with the same idea. "A container is a lightweight VM" is the most common explanation and the source of many later surprises; the accurate model takes one short article.

**[Start here: What Is a Container, Really?](what_is_a_container.md)**

Then make sure the tools work: **[Getting Docker Running on Your Machine](getting_docker_running.md)** covers Docker and Podman on Linux, macOS and Windows, from the command line, without Docker Desktop. Skip it if `docker run hello-world` (or `podman run hello-world`) already works.

---

## Containerizing a Single App

The single-app path has four steps, from source code to an image a team can pull:

<div class="grid cards" markdown>

-   :material-numeric-1-circle: **[Writing Your First Dockerfile](app/first_dockerfile.md)**

    ---

    Turn working code into instructions for building an image, and why their order decides how fast rebuilds are.

-   :material-numeric-2-circle: **[Building and Running Your Image](app/build_and_run.md)**

    ---

    `docker build`, `docker run`, and the gap between "the build succeeded" and "the app works."

-   :material-numeric-3-circle: **[Debugging a Container That Won't Behave](app/debugging.md)**

    ---

    A container that exits immediately, or runs but doesn't answer: how to find out why.

-   :material-numeric-4-circle: **[Sharing It With Your Team](app/sharing_with_your_team.md)**

    ---

    An image that exists only on one laptop helps no one else. Push it to a registry, so a team or a platform can pull it.

</div>

---

## Breaking Up a Monolith

The monolith path also has four steps, and stays at the level of decisions rather than distributed-systems design:

<div class="grid cards" markdown>

-   :material-numeric-1-circle: **[Why the Monolith Has to Move](monolith/why_it_has_to_move.md)**

    ---

    What "get off the VMs" means in practice, and why putting the whole app into one large container buys time without delivering what was asked for.

-   :material-numeric-2-circle: **[Finding the Seams: How to Scope a Microservice](monolith/finding_the_seams.md)**

    ---

    How to tell a real boundary in the code from one that would have to be invented, and why most functions shouldn't become services.

-   :material-numeric-3-circle: **[Containerizing the First Slice](monolith/first_slice.md)**

    ---

    Pick the least risky piece, separate it and containerize it, to prove the approach before the rest of the monolith depends on it.

-   :material-numeric-4-circle: **[Living With a Partial Migration](monolith/living_with_partial_migration.md)**

    ---

    A monolith plus a few services calling it is the normal state for months, sometimes years. How to run that mix safely.

</div>

---

## What's Next

Start with [What Is a Container, Really?](what_is_a_container.md), whichever path applies.
