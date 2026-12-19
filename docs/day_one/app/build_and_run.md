---
date: "2026-07-14 09:45"
title: "docker build vs docker run: What's the Difference"
description: "docker build and docker run, the gap between a successful build and a working container, and how to pass secrets in without baking them into the image."
---

# Building and Running Your Image

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Containerizing a Single App](first_dockerfile.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-package-variant-closed: __Containerizing a Single App__ — step 2 of 4

        ---

        ← [Writing Your First Dockerfile](first_dockerfile.md) · **you are here** · [Debugging a Container That Won't Behave](debugging.md) →

        [Start the deep dive →](first_dockerfile.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

A Dockerfile is only the plan. Two commands turn it into something running: `docker build` reads the Dockerfile and produces an *image*, the blueprint from [What Is a Container, Really?](../what_is_a_container.md), and `docker run` starts a *container* from that image, a running process.

Keeping the two steps separate matters because each proves less than it seems. A clean build shows the image was assembled, not that a container from it will start; a container showing `Up` has started, not necessarily answered a request. That makes three separate checks, build, run and verify, and this article takes them in order, so that a failure points to the step that failed.

## Building the Image

`docker build` reads the Dockerfile top to bottom and runs each instruction as its own layer, the layering that made instruction order matter in [Writing Your First Dockerfile](first_dockerfile.md). Run it from the directory containing the Dockerfile:

⚠️ **Caution (Creates an Image):**

``` bash title="Build the Image"
docker build -t my-api:1.0 .
# [+] Building 9.6s (11/11) FINISHED
# => [1/6] FROM docker.io/library/python:3.14-slim
# => [2/6] WORKDIR /app
# => [3/6] COPY requirements.txt .
# => [4/6] RUN pip install --no-cache-dir -r requirements.txt
# => [5/6] COPY . .
# => [6/6] RUN useradd --create-home appuser
# => exporting to image
# => => naming to docker.io/library/my-api:1.0
```

`-t my-api:1.0` names and tags the image: `my-api` is the name and `1.0` the version. Without a tag, Docker uses `latest`, which says nothing about which version it is. The trailing `.` is the build context: the directory whose files the build can use, here the current one.

!!! info "In Practice, a Pipeline Types This"
    Running `docker build` by hand is how to learn what it does. On a team, the same command usually runs in a CI (continuous integration) pipeline such as GitHub Actions or GitLab CI, started automatically when code merges, followed by the `docker push` from [Sharing It With Your Team](sharing_with_your_team.md). The flags are the same, so knowing the command by hand is what makes the pipeline's configuration readable.

A successful build has produced an image; listing it confirms that:

✅ **Safe (Read-Only):**

``` bash title="Confirm the Image Exists"
docker images my-api
# REPOSITORY   TAG    IMAGE ID       CREATED         SIZE
# my-api       1.0    a1b2c3d4e5f6   6 seconds ago   165MB
```

That's the blueprint, on disk. Nothing has run yet: the first check has passed, and it says nothing about the second.

## Running the Container

The second check is whether a container from the image starts and stays up. `docker run` creates the container: it starts the image's command as a process, with a [writable layer](../what_is_a_container.md#image-vs-container-the-blueprint-and-the-building) of its own.

⚠️ **Caution (Starts a Running Process):**

``` bash title="Run the Container"
docker run -d -p 127.0.0.1:8000:8000 --name my-api-dev my-api:1.0
# 7f8e9d0c1b2a...
```

The long string is the new container's ID: a process started, which says nothing yet about whether it's healthy or reachable. Three flags did the work:

- `-d` runs the container detached, in the background, and returns the terminal.
- `-p 127.0.0.1:8000:8000` publishes port 8000 on this machine's loopback address and forwards it to port 8000 inside the container, the port the `EXPOSE` line recorded.
- `--name my-api-dev` names the container for later commands, instead of the random name Docker would choose.

`-p` causes the most confusion. Without it, the app's port exists only inside the container's own network namespace, its private network stack, and nothing on the machine can reach it, though the app is listening normally.

<figure markdown>

![Publishing a port. curl localhost:8000 on your machine reaches host port 8000, claimed by -p 8000:8000, which Docker forwards to port 8000 inside the container's network namespace, where your app listens on 0.0.0.0:8000. Run the same container without -p and the port exists only inside: nothing routes in.](../../images/build_and_run/port_publish.svg){ width="900" }
<figcaption>Publishing a port is what lets traffic from the host in.</figcaption>
</figure>

!!! warning "Publish to 127.0.0.1 Unless Others Need It"
    `-p 8000:8000`, without an address, publishes the port on *every* network interface, so anyone who can reach the machine can reach the app: on a laptop, everyone on the same Wi-Fi. Docker also redirects traffic to published ports before it reaches the input rules that Ubuntu's `ufw` firewall manages, so `ufw` doesn't block them ([Docker's documentation](https://docs.docker.com/engine/network/packet-filtering-firewalls/)). Prefixing `127.0.0.1:` limits the port to this machine. Publish more widely only when other machines are meant to connect.

### Passing In What the Image Shouldn't Contain

A running container isn't necessarily a correctly configured one. The same image should run in development and in production with different settings, so settings are supplied when the container starts, not built into the image. Ordinary settings go in environment variables:

``` bash title="Pass Settings at Run Time"
docker run -d -p 127.0.0.1:8000:8000 \
  -e PAYMENTS_API_URL="https://payments.internal.example.com" \
  -e LOG_LEVEL="info" \
  --name my-api-dev my-api:1.0
```

For more than a few values, `--env-file` reads them from a file, one `NAME=value` per line, which keeps the command short.

Secrets (API keys, passwords, tokens) need more care than settings. Environment variables are easy to read back: `docker inspect my-api-dev` prints every one, and child processes and crash-reporting tools often copy the whole environment. The safer route is a file that's placed into the container when it starts, which the app reads. Both tools can do it:

=== "Podman"

    ``` bash title="Supply a Secret as a File"
    podman secret create api_key ./secrets/api_key    # (1)!
    podman run -d -p 127.0.0.1:8000:8000 \
      --secret api_key \
      --name my-api-dev my-api:1.0                     # (2)!
    ```

    1. Stores the secret once, from a file holding only the key.
    2. The container sees it as `/run/secrets/api_key`, readable by its user. `podman inspect` shows the secret's name, never its value.

=== "Docker"

    ``` bash title="Supply a Secret as a File"
    docker run -d -p 127.0.0.1:8000:8000 \
      -v "$PWD/secrets/api_key:/run/secrets/api_key:ro" \
      --name my-api-dev my-api:1.0    # (1)!
    ```

    1. Mounts the file read-only at the same path. Plain `docker run` has no `--secret` option (Docker's secrets belong to Swarm and Compose), so this is a bind mount, and the file must be readable by the container's user (`appuser`). On a host with SELinux, such as Fedora or RHEL, add `,z` after `ro` so the container is allowed to read it.

!!! warning "Keep Secret Files Out of Git and the Image"
    Add the `secrets/` directory, and any env file, to both `.gitignore` and [`.dockerignore`](first_dockerfile.md#keep-the-build-context-small). A key that reaches a Git repository or an image layer has to be treated as leaked and replaced.

With the container running, named and configured, the second check has passed. The third is the one that matters to whoever is waiting: does the app work?

## Verifying It Actually Works

A container that `docker ps` lists as `Up` may still not be answering requests. Two checks close that gap: the container's status, then a real request.

✅ **Safe (Read-Only):**

``` bash title="Check the Container Is Running"
docker ps
# CONTAINER ID   IMAGE          COMMAND           STATUS         PORTS                    NAMES
# 7f8e9d0c1b2a   my-api:1.0     "python app.py"   Up 8 seconds   127.0.0.1:8000->8000/tcp   my-api-dev
```

![Running docker build, then docker run, then docker ps to confirm the container actually started](../../images/terminal/docker_build_run.gif)

`STATUS: Up` means the process started and hasn't exited. It does **not** mean the app is serving requests. A request shows whether it is:

``` bash title="Hit the App"
curl http://localhost:8000/health
# {"status": "ok"}
```

If that returns nothing, hangs, or reports "connection refused", the process is up but something inside it isn't working, which is the situation [Debugging a Container That Won't Behave](debugging.md) covers. The container's own output usually says why:

``` bash title="Watch the Logs"
docker logs my-api-dev
# Starting server on port 8000...
# [INFO] Application startup complete
```

All three checks passed in order: the image built, the container started and stayed up, and the app answered. When something goes wrong, finding which of the three failed narrows the problem more than anything else.

## Watch Out For

Four problems come up in almost every first session:

- **"Port is already allocated."** Something on the machine, often a forgotten earlier container, already holds port 8000. `docker ps` finds it; or publish a different host port, `-p 127.0.0.1:8001:8000`.
- **Expecting a running container to pick up code changes.** A container runs the image it was started from. A code change means rebuilding the image, then replacing the container: stop and remove the old one, run a new one.
- **Expecting files written inside the container to last.** The [writable layer](../what_is_a_container.md#image-vs-container-the-blueprint-and-the-building) survives a stop and restart but is deleted with the container. Output written to the terminal (stdout) is kept for `docker logs`. Data that must outlive the container belongs in a **volume**, storage the container engine keeps separately: `-v my-api-data:/app/data` mounts a volume named `my-api-data` at `/app/data`, creating it the first time. Create that directory in the Dockerfile and give it to the app's user (`RUN mkdir /app/data && chown appuser /app/data`, before `USER`), so a new volume starts out writable by the app.
- **Forgetting the container is still running.** With `-d` it keeps running, and using memory, until stopped: `docker stop my-api-dev` at the end of a session.

## Practice Exercises

??? question "Exercise 1: Rebuild and Replace"
    Change one line in the app (a log message, a response string), then get a running container to reflect it.

    ??? tip "Solution"
        ``` bash title="Rebuild, Stop, Replace"
        docker build -t my-api:1.1 .
        docker stop my-api-dev
        docker rm my-api-dev
        docker run -d -p 127.0.0.1:8000:8000 --name my-api-dev my-api:1.1
        ```

        A new tag (`1.1`) isn't required, but it shows which version is running, and the `1.0` image stays available to go back to. `docker rm` is needed because the stopped container still exists and still holds the name `my-api-dev`.

??? question "Exercise 2: Find the Port Conflict"
    Start a container publishing port 8000. Without stopping it, start a second container that also publishes port 8000. Read the error, then fix it by publishing the second container on a different host port.

    ??? tip "Solution"
        The second `docker run -p 127.0.0.1:8000:8000 ...` fails with an error ending `port is already allocated` (Podman's wording differs, but names the port). Each host port can be held by one container at a time. The fix is `-p 127.0.0.1:8001:8000` on the second container, reached at `localhost:8001`. The port *inside* each container can be the same, because each has its own network namespace; only the host side must be unique.

## Quick Recap

| Command | What It Does |
|---------|---------------|
| `docker build -t name:tag .` | Builds an image from the Dockerfile in the current directory |
| `docker images` | Lists images that exist locally |
| `docker run -d -p 127.0.0.1:host:container --name x image` | Starts a container in the background, with a port published to this machine only |
| `-e KEY=value` / `--env-file` | Passes settings in at run time, not build time |
| `podman run --secret name` / `-v file:/run/secrets/name:ro` | Supplies a secret as a file, not an environment variable |
| `-v volume:/path` | Keeps data in a volume that outlives the container |
| `docker ps` | Shows running containers and their status |
| `docker logs <name>` | Shows a container's stdout/stderr output |
| `docker stop <name>` | Stops a running container |

## What's Next

[Debugging a Container That Won't Behave](debugging.md) covers what to do when one of the three checks fails.

## Further Reading

### Official Documentation

- [`docker build` Reference](https://docs.docker.com/reference/cli/docker/build/) — full flag reference
- [`docker run` Reference](https://docs.docker.com/reference/cli/docker/container/run/) — full flag reference
- [`podman secret create`](https://docs.podman.io/en/latest/markdown/podman-secret-create.1.html) — storing secrets for `--secret`
- [Docker: Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/) — how published ports interact with the host firewall
- [Docker: Volumes](https://docs.docker.com/engine/storage/volumes/) — named volumes in full

### Related Articles

- [Writing Your First Dockerfile](first_dockerfile.md) — the image this article builds and runs
- [Day One Overview](../overview.md) — see both Day One pathways
