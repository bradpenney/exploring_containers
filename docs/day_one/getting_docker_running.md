---
date: "2026-07-15 09:00"
title: "Install Docker or Podman: No Docker Desktop Needed"
description: "Install Podman or Docker from the command line on Linux, macOS or Windows, without Docker Desktop, and confirm it works before writing the first Dockerfile."
---

# Getting Docker Running on Your Machine

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Your App Has to Become a Container](what_is_a_container.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-docker: __Your App Has to Become a Container__ — step 2 of 2

        ---

        ← [What Is a Container, Really?](what_is_a_container.md) · **you are here** · *(last step)* →

        [Start the deep dive →](what_is_a_container.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

!!! tip "Skip This If You Can"
    Skip to [Writing Your First Dockerfile](app/first_dockerfile.md) if `docker run hello-world` (or `podman run hello-world`) already works.

The rest of Day One assumes `docker` or `podman` is a command that works. This article gets one of them installed and checked, on Linux, macOS or Windows.

Everything below is done from the command line, without Docker Desktop. Docker Desktop is a graphical app that manages its engine for you, and two things count against it here. A server, a CI (continuous integration) runner or an SSH session has no graphical interface, so the command-line setup is the one that carries over. And Docker Desktop is free only for personal use, education, non-commercial open source, and businesses with fewer than 250 employees *and* under US$10 million in annual revenue; larger companies need a paid subscription ([Docker's license terms](https://docs.docker.com/subscription/desktop-license/)). The command-line engines below, and Podman, carry no such condition.

## Why Every OS Needs Something Different Underneath

A container shares the host's kernel, as [What Is a Container, Really?](what_is_a_container.md#two-ways-to-isolate-a-program) explained. Linux has that kernel already, so installing Docker or Podman there is installing a program. macOS and Windows have no Linux kernel, so on both, running Linux containers means running a small Linux virtual machine (VM) underneath. Docker Desktop hides that VM; the tools below start and stop it with a command.

<figure markdown>
![Three routes to the docker or podman CLI. Linux runs it on the native kernel with no VM needed. macOS uses Colima or podman machine, a small Linux VM managed from the CLI. Windows uses WSL2, a real Linux distribution running under Windows. Every route ends at a real Linux kernel.](../images/getting_docker_running/per_os.svg){ width="900" }
<figcaption>Different plumbing per OS, the same Linux kernel at the end.</figcaption>
</figure>

## Installing It

=== ":material-linux: Linux"

    No VM is needed: the kernel is already there.

    **Podman** is the simpler and safer start on Linux. It has no background service (daemon), needs no group membership, and runs containers as your own user rather than as root ("rootless"):

    ``` bash title="Install Podman (Debian/Ubuntu)"
    sudo apt update
    sudo apt install -y podman
    ```

    ``` bash title="Install Podman (Fedora/RHEL)"
    sudo dnf install -y podman
    ```

    Podman accepts the same commands as Docker, so every `docker` command in Day One works with `podman` in its place. Running `alias docker=podman` makes that automatic.

    **Docker** comes from the distribution's own package. Its engine runs as a root service, and adding yourself to the `docker` group lets you use it without `sudo`:

    ``` bash title="Install Docker (Debian/Ubuntu)"
    sudo apt update
    sudo apt install -y docker.io
    sudo systemctl enable --now docker
    sudo usermod -aG docker "$USER"
    ```

    ``` bash title="Install Docker (Fedora)"
    sudo dnf install -y moby-engine
    sudo systemctl enable --now docker
    sudo usermod -aG docker "$USER"
    ```

    The group change applies from your next login: log out and back in (or run `newgrp docker` in the current shell) before `docker` works without `sudo`. RHEL's own repositories don't include Docker at all, only Podman; Docker on RHEL needs Docker's own repository.

    !!! danger "The `docker` Group Is Root Access"
        Anyone in the `docker` group can start a container that mounts the host's whole filesystem and changes anything on it, so membership is equivalent to root on that machine ([Docker's documentation](https://docs.docker.com/engine/install/linux-postinstall/) says so too). That's acceptable on your own laptop. On a shared machine or a server, use Podman, or Docker's [rootless mode](https://docs.docker.com/engine/security/rootless/), instead of adding people to the group.

    Either tool works for [Writing Your First Dockerfile](app/first_dockerfile.md).

=== ":material-apple: macOS"

    macOS has no Linux kernel, so both options run a small Linux VM, started and stopped from the terminal. [Homebrew](https://brew.sh/) installs both.

    **Docker**, through [Colima](https://github.com/abiosoft/colima), which runs the VM and the Docker engine inside it; Homebrew's `docker` package is only the command-line client:

    ``` bash title="Install and Start Docker via Colima (Homebrew)"
    brew install docker colima
    colima start
    ```

    `colima start` brings up the VM in the background, and `docker` commands work once it returns. No account is needed.

    **Podman**, with its own VM command:

    ``` bash title="Install and Start Podman (Homebrew)"
    brew install podman
    podman machine init
    podman machine start
    ```

    !!! info "First Start Takes a Minute"
        Both `colima start` and `podman machine start` download a Linux VM image the first time, then boot it. Later starts are much faster, because the image is kept.

=== ":material-microsoft-windows: Windows"

    On Windows, the command-line route is WSL2 (Windows Subsystem for Linux, version 2), which runs a real Linux distribution in a lightweight VM. Install it, then follow the **:material-linux: Linux** tab inside it, unchanged.

    ``` powershell title="Install WSL2 (PowerShell, as Administrator)"
    wsl --install
    ```

    Restart when asked. On first launch it installs Ubuntu by default and asks for a Linux username and password; after that, the Ubuntu terminal is a full Linux system with a real Linux kernel.

    Many tutorials instead install Docker Desktop on the Windows side and enable its "WSL2 backend". That's the graphical route this article avoids: run the **:material-linux: Linux** tab's commands inside the Ubuntu terminal, and nothing needs installing on the Windows side.

## Confirm It Works

One command checks the whole chain, from the command-line tool through the VM (where there is one) to a running container:

=== "Docker"

    ✅ **Safe (Read-Only):**

    ``` bash title="Run the Test Container"
    docker run hello-world
    # Hello from Docker!
    # This message shows that your installation appears to be working correctly.
    # ...
    ```

=== "Podman"

    ✅ **Safe (Read-Only):**

    ``` bash title="Run the Test Container"
    podman run hello-world
    # Hello from Docker!
    # This message shows that your installation appears to be working correctly.
    # ...
    ```

    The message says "Docker" under Podman too, because the text is part of the `hello-world` image. If it printed, the rest of Day One will work as written.

## Watch Out For

These four problems account for most failed first runs:

- **"Permission denied" talking to the Docker daemon, right after install (Linux).** The shell session started before the `docker` group change. Log out and back in, or run `newgrp docker`.
- **Running Linux commands in PowerShell.** `wsl --install` sets up Linux but doesn't change the shell you're typing into. Open the "Ubuntu" app from the Start menu, or type `wsl`, to get the Linux prompt before running `apt` or `docker`.
- **Not knowing which tool answers to `docker`.** Fedora and RHEL offer a `podman-docker` package that makes `docker` run `podman`. It's useful once you know it's installed, and confusing if you've forgotten. `docker --version` says which one answers.
- **A slow first container on macOS.** Colima and `podman machine` give their VM modest CPU and memory by default. `colima start --cpu 4 --memory 8` gives it more; for Podman, `podman machine set --cpus 4 --memory 8192` while the machine is stopped.

## Practice Exercises

??? question "Exercise 1: Verify and Identify"
    Run the test container with the tool you installed. Then, without looking back, explain in one sentence what happened between typing the command and seeing "Hello from Docker!", naming each layer involved.

    ??? tip "Solution"
        The command-line tool (`docker` or `podman`) asked a container engine, running directly on Linux or inside a Linux VM on macOS and Windows, to pull the `hello-world` image from a registry, run it as a container, and send its output back to the terminal. On every OS the container ran on a real Linux kernel; only the amount of machinery in between differs.

??? question "Exercise 2: Confirm Group Membership Took Effect (Linux only)"
    On Linux, after adding yourself to the `docker` group and logging back in, confirm the membership applied, without re-running `docker run hello-world` to find out.

    ??? tip "Solution"
        ``` bash title="Check Group Membership"
        groups
        # should list "docker" among the output
        ```

        If `docker` isn't listed, the new login hasn't happened yet: log out of the desktop session completely (closing the terminal isn't enough) and back in, then check again. Podman users can skip this exercise: Podman needs no group.

## Quick Recap

| OS | Tool | What Runs the Container | Install Path |
|---|---|---|---|
| Linux | Podman (rootless) or Docker | The host kernel, directly | `apt`/`dnf` package, no VM |
| macOS | Docker | Colima-managed Linux VM | `brew install docker colima && colima start` |
| macOS | Podman | `podman machine`-managed VM | `brew install podman && podman machine init && podman machine start` |
| Windows | Docker or Podman | A real Linux distro under WSL2 | `wsl --install`, then the Linux path inside it |

## What's Next

The path now splits: [Writing Your First Dockerfile](app/first_dockerfile.md) for a single app, or [Why the Monolith Has to Move](monolith/why_it_has_to_move.md) for a monolith.

## Further Reading

### Official Documentation

- [Docker Engine Install Docs](https://docs.docker.com/engine/install/) — official, distro-by-distro install instructions
- [Podman Installation](https://podman.io/docs/installation) — official install instructions, all platforms
- [Colima](https://github.com/abiosoft/colima) — the command-line container runtime for macOS used above
- [Docker: Rootless mode](https://docs.docker.com/engine/security/rootless/) — running the Docker engine without root
- [Install WSL](https://learn.microsoft.com/en-us/windows/wsl/install) — Microsoft's official WSL2 setup guide

### Related Articles

- [What Is a Container, Really?](what_is_a_container.md) — the kernel-sharing concept this article's OS differences come from
- [Day One Overview](overview.md) — see both Day One pathways
