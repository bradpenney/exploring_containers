---
date: "2026-07-12 12:00"
title: "Docker, Podman, and Runtimes"
description: "Containers explained from the kernel up: what a container is, writing and building an image with Docker or Podman, debugging it, and moving a monolith off VMs."
---

<img src="images/exploring_containers.png" alt="Exploring Containers" class="img-responsive-right" width="300">

# Welcome to Exploring Containers

A container is an ordinary process that the Linux kernel isolates from the rest of the machine, and most container problems are easier once that's clear. This site treats containers as a subject of their own: what isolates the process, how an image is built and stored, and the tools (Docker and Podman) that do both.

## Who Is This For?

[Day One](day_one/overview.md) starts with what a container is and getting the tools working, then splits into two paths:

<div class="grid cards two-col" markdown>

-   :material-application: **One App to Containerize**

    ---

    A web service, an API, or an ETL (extract, transform, load) job that has to run as a container before a team or a platform can use it. This path goes from the first Dockerfile to an image in a registry.

    [:octicons-arrow-right-16: Containerizing a Single App](day_one/overview.md#containerizing-a-single-app)

-   :material-office-building: **A Monolith Leaving Its VMs**

    ---

    One large application that has to move off virtual machines (VMs), which raises the question of what, if anything, should become a separate service. This path covers finding the boundaries and moving the first piece out.

    [:octicons-arrow-right-16: Breaking Up a Monolith](day_one/overview.md#breaking-up-a-monolith)

</div>

## Why a Site Just for Containers?

Containers sit in the middle of the stack. Below them are the Linux kernel features they're built from, covered on [Exploring Linux](https://linux.bradpenney.io); above them, Kubernetes runs them as its unit of deployment, covered on [Exploring Kubernetes](https://k8s.bradpenney.io). The middle layer has enough in it to need its own site: the runtimes that start containers (`runc`, `containerd`, CRI-O), the OCI (Open Container Initiative) standards for images and runtimes, Docker and Podman, and the security practice around all of them.

!!! info "Where This Fits"
    How Kubernetes runs containers (the kubelet, the Container Runtime Interface, Pods, `initContainers`) is on [Exploring Kubernetes](https://k8s.bradpenney.io). This site covers the container itself: the image, the runtime, the tools and the isolation.

## Part of the BradPenney.io Network

This site is part of a family of progressive technical learning resources:

- [Exploring Linux](https://linux.bradpenney.io) — the namespaces and cgroups a container is actually built from
- [Exploring Kubernetes](https://k8s.bradpenney.io) — the orchestrator that consumes containers as its unit of deployment
- [Exploring GitOps](https://gitops.bradpenney.io) — how a built image feeds into a Flux-managed deployment pipeline

## Subscribe by RSS

New articles appear in the [RSS feed](https://containers.bradpenney.io/feed_rss_created.xml) as they're published, with no email sign-up.

<a href="https://iheartrss.com/"><img src="https://iheartrss.com/iheartrss-dark.svg" alt="I ♥ RSS" width="88" height="31"></a>
