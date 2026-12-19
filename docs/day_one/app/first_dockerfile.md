---
date: "2026-07-14 09:30"
title: "Writing Your First Dockerfile (Without the Bloat)"
description: "A working Dockerfile for an existing app, line by line: a small official base image, layer order that keeps rebuilds fast, a .dockerignore, and a non-root user."
---

# Writing Your First Dockerfile

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Containerizing a Single App](first_dockerfile.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-package-variant-closed: __Containerizing a Single App__ — step 1 of 4

        ---

        ← *(first step)* · **you are here** · [Building and Running Your Image](build_and_run.md) →

        [Start the deep dive →](first_dockerfile.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

!!! tip "Prerequisites"
    Read [What Is a Container, Really?](../what_is_a_container.md) first if you haven't, and make sure `docker` actually runs on your machine — [Getting Docker Running on Your Machine](../getting_docker_running.md) covers that if it doesn't yet.

Working code that runs fine on one machine is the easy part. The moment someone needs it to run *anywhere else*, "it works on my machine" stops being an acceptable answer.

A Dockerfile is the fix: a plain-text list of instructions that tells Docker exactly how to build an image containing your app and everything it needs to run. Not a script that Docker executes top to bottom like a shell script — a series of layered steps, each one building on the last.

!!! tip "Docker or Podman? Everything Here Works with Both"
    Day One uses `docker` commands because Docker is the tool most workplaces meet first. [Podman](https://podman.io/) is worth knowing from the start: it has **no root daemon** and runs containers **rootless by default**, as your own user rather than root, which is the security standard this site teaches. Its commands match Docker's, so every command in this path works with `podman` in place of `docker` (`alias docker=podman` is a common setup), and it builds the same Dockerfile unchanged. [Getting Docker Running on Your Machine](../getting_docker_running.md) installs either one.

## What You'll Learn

- The instructions every Dockerfile needs, and what each one does
- Why the `FROM` line rarely needs a full operating system
- Why instruction *order* decides how fast rebuilds are
- Running the app as a non-root user from the first Dockerfile

## The Instructions, One at a Time

A Dockerfile is a plain text file of instructions for building an image, read top to bottom. Here's a complete one for a small Python API; for another language the shape is the same and only the commands change.

``` bash title="Dockerfile" linenums="1"
FROM python:3.14-slim  # (1)!

WORKDIR /app  # (2)!

COPY requirements.txt .  # (3)!
RUN pip install --no-cache-dir -r requirements.txt

COPY . .  # (4)!

RUN useradd --create-home appuser  # (5)!
USER appuser

EXPOSE 8000  # (6)!

CMD ["python", "app.py"]  # (7)!
```

1. The base image: an image someone else built, which this one is layered on top of. `slim` is a trimmed variant, which keeps the final image small.
2. Every instruction after this runs in `/app` inside the image, created if it doesn't exist.
3. Copy *only* the dependency list first, and install the dependencies as their own step before the code is copied in. This order is what makes rebuilds fast; more on that below.
4. Now copy the rest of the application code.
5. Create an ordinary user and switch to it for every later instruction and for the running container. Images run as `root` unless told otherwise.
6. Records which port the app listens on. It doesn't open the port; [Building and Running Your Image](build_and_run.md) covers publishing it.
7. The command a container runs when it starts from this image, as `appuser` because of the `USER` line.

!!! warning "Run as Non-Root From the First Dockerfile"
    Containers run as root unless the image or the run command says otherwise, so the two lines above (`useradd` and `USER`) are the fix, not a formality. Under Docker's default setup, root in a container is the host's root user with some privileges removed: if an attacker gets code running in the app and then escapes the container, they're root on the host. Running the app as an ordinary user removes that step. Podman's rootless mode adds a second safeguard, mapping even the container's root to your own unprivileged user on the host, but the image should still not rely on it.

## Choosing a Base Image: You Don't Need an Operating System

A common first Dockerfile starts from a familiar operating system: `FROM ubuntu:24.04`, then `RUN apt-get update && apt-get install -y python3 python3-pip`, building up the way a server would be set up. It works, and it produces an image nearly four times larger than it needs to be.

A container is [a process using the host's kernel](../what_is_a_container.md#two-ways-to-isolate-a-program), so its image needs only the files that process uses, not a general-purpose OS. The Ubuntu base itself is small (81 MB), but installing Python through `apt` brings compilers, headers and other packages the app never calls: in a test build, 574 MB in all. Every one of those megabytes is pulled, stored, scanned for vulnerabilities and patched, for no benefit to the app.

<figure markdown>
![Two images drawn to scale. FROM ubuntu:22.04, about 700 MB or more: a full OS with a package manager, coreutils and hundreds of unused tools, then apt-installed Python and build tools you forgot to clean up, then your app. FROM python:3.12-slim, about 130 MB: a trimmed Debian base with Python already built, then your app. Every extra megabyte is pulled, stored and scanned.](../../images/first_dockerfile/base_images.svg){ width="900" }
<figcaption>Most of the size comes from the base you choose.</figcaption>
</figure>

The Dockerfile above starts from an **official language image** instead. `python:3.14-slim`, `node:26-slim` and their equivalents for other languages are Docker Official Images, maintained by Docker together with each language's maintainers. They contain the language runtime, already built, on a trimmed Debian base: 149 MB for `python:3.14-slim`, with nothing to `apt-get install` by hand. The `FROM` line answers "which operating system?" with as little as possible.

!!! info "The Suffix Ladder: -slim, -alpine, and Beyond"
    Official language images usually come in a few variants. `-slim`, used throughout this article, is a sound default: small, but still a Debian base with a shell and a package manager, which [Debugging a Container That Won't Behave](debugging.md) relies on when it opens a shell inside a container. `-alpine` variants are smaller, but use a different C library (`musl` instead of `glibc`), which sometimes breaks compiled dependencies in confusing ways. Smaller still are multi-stage builds, which compile in one image and copy only the result into another, and "distroless" images, which have no shell at all; both trade easy debugging for size and a smaller attack surface.

## Why Instruction Order Matters

Each instruction in a Dockerfile produces a layer, and the builder caches each one. If an instruction and everything it depends on are unchanged since the last build, the cached layer is reused. That's why the Dockerfile above copies `requirements.txt` and installs dependencies **before** copying the rest of the code.

The alternative copies everything first and installs dependencies after:

``` dockerfile title="The Slow Way: Don't Do This"
FROM python:3.14-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["python", "app.py"]
```

Change one line of application code and rebuild, and the `COPY . .` layer has changed, which invalidates every layer after it, including the dependency install. Every code change reinstalls every dependency, though none of them changed.

The same edit against both orderings shows where the cache breaks:

<figure markdown>
![The same edit to app.py against two Dockerfile orderings. With dependencies copied first: FROM, COPY requirements.txt and RUN pip install stay cached; only COPY . . and RUN useradd rebuild, in seconds. With everything copied first: FROM stays cached, but COPY . . rebuilds and so does RUN pip install, reinstalling every dependency every time, in minutes. Order layers from least to most frequently changed.](../../images/first_dockerfile/layer_cache.svg){ width="900" }
<figcaption>Same edit, same Dockerfile lines, different order: seconds against minutes.</figcaption>
</figure>

With the dependency list copied first, the install layer is rebuilt only when the dependencies change, and everyday code edits rebuild in seconds. The general rule: order instructions from the least often changed to the most.

## Keep the Build Context Small

`docker build` sends the whole project directory to the builder as the "build context": the `.git` folder, virtual environments and anything else there, unless told otherwise. A `.dockerignore` file, which Podman also reads, lists what to leave out:

``` text title=".dockerignore"
.git
__pycache__/
*.pyc
.venv/
.env
```

The last line matters beyond speed: `.env` files often hold secrets. Leaving them out of the build context means `COPY . .` can't copy a credential into an image layer, where anyone who pulls the image could read it.

## Watch Out For

Four mistakes account for most first-Dockerfile problems:

- **Starting from a general-purpose OS image (`ubuntu`, `debian`) instead of a language image.** A bigger download, a slower build and more to patch, for the same running app; see [Choosing a Base Image](#choosing-a-base-image-you-dont-need-an-operating-system) above.
- **Using `:latest`, or no tag, for the base image.** `python:latest` becomes Python 3.15 one day without warning. `python:3.14-slim` holds the Python version, though the tag still moves to new patch releases and Debian updates; tags are labels that can be moved. Only a digest, `python:3.14-slim@sha256:…`, names one exact image, and production builds should use one.
- **Baking in secrets.** API keys, passwords and tokens don't belong in a copied file or an `ENV` line: they stay in the image's layers, readable by anyone who can pull it. [Building and Running Your Image](build_and_run.md) covers supplying them when the container runs.
- **Expecting `EXPOSE` to publish a port.** It's documentation for people and tools; the port is published when the container runs, not when the image is built.

## Practice Exercises

??? question "Exercise 1: Rescue an Oversized Dockerfile"
    You're handed this Dockerfile for a small Python script:

    ``` dockerfile title="Dockerfile"
    FROM ubuntu:22.04
    RUN apt-get update && apt-get install -y python3 python3-pip
    WORKDIR /app
    COPY . .
    RUN pip3 install -r requirements.txt
    CMD ["python3", "app.py"]
    ```

    It works, but the image is over 500 MB for a script with two dependencies. Rewrite it from a better `FROM` line and explain what you removed.

    ??? tip "Solution"
        ``` dockerfile title="Dockerfile" linenums="1"
        FROM python:3.14-slim
        WORKDIR /app
        COPY requirements.txt .
        RUN pip install --no-cache-dir -r requirements.txt
        COPY . .
        CMD ["python", "app.py"]
        ```

        Replacing `ubuntu:22.04` and the `apt-get install` with `python:3.14-slim` removes the packages `apt` pulled in alongside Python (compilers, headers, documentation) and the package lists `apt-get update` left behind. The official image already contains the Python runtime, maintained and patched by its maintainers rather than by you. The rewrite also copies `requirements.txt` first, for the caching reason in the next section, and `--no-cache-dir` stops `pip` keeping its download cache in the image.

??? question "Exercise 2: Fix the Cache-Busting Dockerfile"
    You're handed this Dockerfile for a Node.js app:

    ``` dockerfile title="Dockerfile"
    FROM node:26-slim
    WORKDIR /app
    COPY . .
    RUN npm install
    CMD ["node", "server.js"]
    ```

    Rewrite it so that editing `server.js` doesn't make the dependency install run again.

    ??? tip "Solution"
        ``` dockerfile title="Dockerfile" linenums="1"
        FROM node:26-slim
        WORKDIR /app
        COPY package*.json ./
        RUN npm ci --omit=dev
        COPY . .
        CMD ["node", "server.js"]
        ```

        Copying `package.json` and `package-lock.json` first means the install layer is rebuilt only when dependencies change, not on every source edit. The rewrite also switches to `npm ci`, which installs exactly the versions in `package-lock.json` and fails if the lock file is missing or out of date, where `npm install` may update it; that's what makes builds repeatable. `--omit=dev` leaves out development-only packages.

??? question "Exercise 3: Add the Non-Root Default"
    Make the fixed Dockerfile from Exercise 2 run the app as a non-root user.

    ??? tip "Solution"
        ``` dockerfile title="Dockerfile" linenums="1"
        FROM node:26-slim
        WORKDIR /app
        COPY package*.json ./
        RUN npm ci --omit=dev
        COPY . .
        USER node
        CMD ["node", "server.js"]
        ```

        The official Node images already include an ordinary user named `node` (UID 1000), so there's no need to create one; for an image without one, `RUN useradd --create-home appuser` as in the Python example. `USER` comes after the install, because `npm ci` writes to `/app`. The copied files stay owned by `root`, so the app can read them but not write to `/app`; [Debugging a Container That Won't Behave](debugging.md) shows what that looks like when an app needs to write. Running `docker run --rm IMAGE id` confirms the user: `uid=1000(node)`.

## Quick Recap

| Instruction | What It Does |
|-------------|---------------|
| `FROM` | Sets the base image everything else builds on |
| `WORKDIR` | Sets the working directory for every instruction after it |
| `COPY` | Copies files from your machine into the image |
| `RUN` | Executes a command while building the image (installs, setup) |
| `USER` | Sets the user for later instructions and for the running container |
| `EXPOSE` | Documents which port the app listens on |
| `CMD` | The command that runs when a container starts |

## What's Next

[Building and Running Your Image](build_and_run.md) turns this Dockerfile into an image and runs it.

## Further Reading

### Official Documentation

- [Dockerfile Reference](https://docs.docker.com/reference/dockerfile/) — every instruction, in full
- [Docker Build Best Practices](https://docs.docker.com/build/building/best-practices/) — the official guidance this article's defaults are drawn from
- [npm ci](https://docs.npmjs.com/cli/commands/npm-ci/) — how it differs from `npm install`

### Related Articles

- [What Is a Container, Really?](../what_is_a_container.md) — the image-vs-container distinction this article builds on
- [Day One Overview](../overview.md) — see both Day One pathways
