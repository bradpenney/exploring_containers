---
date: "2026-07-14 10:00"
title: "How to Debug a Docker Container: Logs & Inspect"
description: "Diagnose a container that exits at once or runs without answering: exit codes, docker logs, docker inspect, docker exec, and an app listening on 127.0.0.1."
---

# Debugging a Container That Won't Behave

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Containerizing a Single App](first_dockerfile.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-package-variant-closed: __Containerizing a Single App__ — step 3 of 4

        ---

        ← [Building and Running Your Image](build_and_run.md) · **you are here** · [Sharing It With Your Team](sharing_with_your_team.md) →

        [Start the deep dive →](first_dockerfile.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

A container that won't behave usually fails in one of two ways, and each calls for a different first move. Either it exits as soon as it starts (`docker ps` doesn't list it), or it stays up and nothing gets a response. The first is a crash, and the container leaves evidence behind. The second leaves less, and takes more digging.

<figure markdown>
![Triage for a misbehaving container. Does docker ps show it Up? No, it exited: run docker ps -a and read the exit code. Exit 1 means the app crashed, and docker logs has the traceback; exit 137 means it was killed from outside, so check docker inspect for OOMKilled. Yes, but nothing responds: what does curl get? A reset or empty reply means the app is bound to 127.0.0.1, so fix the listen address; refused outright means no or the wrong -p mapping, so check the PORTS column; still unclear, docker exec -it into a shell and look from the inside.](../../images/debugging/triage.svg){ width="900" }
<figcaption>Exited or silent: two failure modes, two different first moves.</figcaption>
</figure>

## Failure Mode One: The Container Exits Immediately

The first check is whether `docker ps` lists the container at all:

``` bash title="It's Not There"
docker ps
# CONTAINER ID   IMAGE       COMMAND   STATUS   PORTS   NAMES
# (nothing)
```

An empty list doesn't mean the container never existed. `docker ps` shows only *running* containers, so a container that should stay up and isn't listed has started and then stopped. `-a` includes stopped containers, with how each one ended:

✅ **Safe (Read-Only):**

``` bash title="Check Containers Including Stopped Ones"
docker ps -a
# CONTAINER ID   IMAGE        COMMAND           STATUS                      NAMES
# 7f8e9d0c1b2a   my-api:1.0   "python app.py"   Exited (1) 4 seconds ago    my-api-dev
```

The number in parentheses is the process's exit code, and it's the first clue. Codes above 128 mean the process was ended by a signal, and subtracting 128 gives the signal's number:

| Exit code | Meaning | Usual cause |
|-----------|---------|-------------|
| `0` | Finished normally | The command did its work and ended; a web app shouldn't |
| `1` (or another low number) | The app reported an error | A crash: the logs say why |
| `137` | Killed by `SIGKILL` (128 + 9) | Out of memory, or `docker stop` gave up waiting (below) |
| `139` | Segmentation fault, `SIGSEGV` (128 + 11) | A crash in compiled code, often a native library |
| `143` | Ended by `SIGTERM` (128 + 15) | A normal `docker stop` |

A 137 has two common causes, and `docker inspect` tells them apart:

``` bash title="Confirm an Out-of-Memory Kill"
docker inspect -f '{{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}' my-api-dev
# 137 OOMKilled=true
```

`OOMKilled=true` means the container hit its memory limit, or the host ran out of memory. `OOMKilled=false` usually means `docker stop` sent `SIGTERM`, waited 10 seconds, and then sent `SIGKILL`, because the app ignored the first signal. That happens to many apps in containers for a specific reason: the app is the container's first process, PID 1, and the kernel doesn't apply the default "terminate" action to PID 1, so a program without its own `SIGTERM` handler never stops. Running with `--init` puts a small init process in as PID 1, which passes the signal on; in a test, the same Python app then stopped at once with exit code 143 instead of waiting out the 10 seconds.

For the other codes, the logs have the story:

``` bash title="Read the Crash"
docker logs my-api-dev
# Traceback (most recent call last):
#   File "/app/app.py", line 12, in <module>
#     PAYMENTS_API_URL = os.environ["PAYMENTS_API_URL"]
# KeyError: 'PAYMENTS_API_URL'
```

That's the most common first crash, and it isn't a Docker problem: it's [a setting that wasn't passed in](build_and_run.md#passing-in-what-the-image-shouldnt-contain). The image is fine; the app stops the moment it runs because a value it expects isn't in its environment. `docker inspect -f '{{.Config.Env}}' my-api-dev` lists the variables the container was started with.

The next most common is a permission error: [the Dockerfile switched to a non-root user](first_dockerfile.md), and that user doesn't own a directory the app writes to.

``` bash title="A Permission Crash"
docker logs my-api-dev
# PermissionError: [Errno 13] Permission denied: '/app/cache'
```

The fix belongs in the Dockerfile, not the running container: create the directory and give it to `appuser` before the `USER` line (`RUN mkdir /app/cache && chown appuser /app/cache`), or point the app at a location it may write to, such as `/tmp`.

In the first failure mode, the container never stayed up, and its exit code and logs usually explained why. In the second, nothing in `docker ps` looks wrong.

## Failure Mode Two: It Runs, But Nothing Responds

Here the container is listed and looks healthy:

``` bash title="It Looks Fine"
docker ps
# CONTAINER ID   IMAGE        STATUS         PORTS                      NAMES
# 7f8e9d0c1b2a   my-api:1.0   Up 2 minutes   127.0.0.1:8000->8000/tcp   my-api-dev
```

The status is `Up` and the port is published, yet `curl http://localhost:8000` fails.

How it fails is the clue. **"Connection reset by peer", or an empty reply, usually means the app is listening on `127.0.0.1` instead of `0.0.0.0`.** Every container has its own network namespace, with its own loopback address, so `127.0.0.1` inside the container means "this container only". A published port delivers traffic to the container's network interface, not to its loopback, so an app listening only on loopback never receives it, and the connection is dropped. On a laptop the distinction never came up, because the browser and the app shared one loopback. The fix is in the app's start command or configuration, not in Docker: listen on `0.0.0.0`, which means every interface the container has. Many frameworks' development servers default to `127.0.0.1`, for example `flask run` without `--host 0.0.0.0`.

**"Connection refused" or "could not connect"** usually means the port isn't published at all (no `-p`, or a different port), which the `PORTS` column shows, or the app hasn't started listening yet.

Sometimes neither the logs nor these checks explain enough: the error is generic, or the app says it's listening and still can't be reached. Then the next step is the same for both failure modes: look from inside the container.

## Getting a Shell Inside a Running Container

`docker exec` runs a command inside a running container, much as SSH runs one on a server. With a shell as the command, you can look around as the app sees things:

⚠️ **Caution (Runs Commands Inside the Container):**

``` bash title="Open a Shell Inside the Container"
docker exec -it my-api-dev sh
# $
```

`-it` makes the session interactive. `sh` is the shell most likely to exist, since not every image includes `bash`. The `$` prompt shows the shell runs as the container's user, here `appuser`. From inside:

``` bash title="Check What the App Sees"
env | grep PAYMENTS_API_URL       # (1)!
ls -la /app/cache                  # (2)!
cat /proc/1/cmdline | tr '\0' ' '  # (3)!
```

1. Did the setting reach the container?
2. Does the directory exist, and who owns it?
3. What is PID 1, the app, actually running? Slim images often lack `ps`, but `/proc` is always there.

Leave with `exit` or Ctrl+D. The session joins the existing container; it doesn't create a new one. Files changed inside stay changed for as long as the container exists, including across a restart, and disappear when it's removed.

That's the diagnostic sequence: is it running? If not, what exit code and logs did it leave? If it is, is it reachable, and how does the connection fail? And when the outside doesn't explain enough, look from inside.

## Watch Out For

Three habits make debugging slower:

- **Fixing the problem by editing files inside the container.** The change lives in that container's writable layer: it survives a restart but vanishes when the container is replaced, and every other container from the image still has the bug. Fix the Dockerfile or the code, rebuild, and replace the container.
- **Taking `Up` to mean healthy.** It means the process hasn't exited, nothing more. [Send it a request](build_and_run.md#verifying-it-actually-works).
- **Chasing a Docker problem that's an application problem.** Most first container failures are ordinary application bugs (a missing setting, an unhandled exception, the wrong listen address) that look like container problems only because the setting is unfamiliar.

## Practice Exercises

??? question "Exercise 1: Diagnose From the Exit Code"
    `docker ps -a` shows your container as `Exited (1)`. What's your very next command, and what are you looking for?

    ??? tip "Solution"
        `docker logs <container-name>`. Exit code `1` means the app itself reported an error, and the logs usually contain the traceback or message saying what (a missing setting, an unhandled exception, a failed dependency), which turns "it crashed" into a specific bug.

??? question "Exercise 2: The Silent Container"
    A container shows `Up 5 minutes` and the expected port mapping, but `curl localhost:8000` reports "Connection reset by peer". `docker logs` shows the app started normally. What do you check first?

    ??? tip "Solution"
        Whether the app listens on `0.0.0.0` or on `127.0.0.1` (`localhost`). A reset connection plus clean startup logs is the usual sign: the app is listening, but only on the container's own loopback address, which the published port doesn't reach. The startup log often says which address it bound to, for example `Running on http://127.0.0.1:8000`; otherwise check the app's start command or configuration.

## Quick Recap

| Symptom | Likely Cause | Where to Look |
|---------|--------------|----------------|
| Not in `docker ps`, exit code 1 | App crashed on startup | `docker logs` |
| Exit code 137, `OOMKilled=true` | Out of memory | Memory limit or host memory |
| Exit code 137, `OOMKilled=false`, after a 10-second `docker stop` | App ignored `SIGTERM` as PID 1 | Run with `--init`, or handle `SIGTERM` in the app |
| `Up`, but connections reset or come back empty | App listening on `127.0.0.1` instead of `0.0.0.0` | App's listen address |
| `curl` refused outright | No port published, wrong mapping, or app not listening yet | `PORTS` column, `docker logs` |
| Unclear from logs alone | Need to look inside | `docker exec -it <name> sh` |

## What's Next

[Sharing It With Your Team](sharing_with_your_team.md) gets the image into a registry, so others can pull it.

## Further Reading

### Official Documentation

- [`docker logs` Reference](https://docs.docker.com/reference/cli/docker/container/logs/)
- [`docker exec` Reference](https://docs.docker.com/reference/cli/docker/container/exec/)
- [`docker run` options](https://docs.docker.com/reference/cli/docker/container/run/) — including `--init`, which adds an init process as PID 1

### Deep Dives

- [Processes](https://linux.bradpenney.io/essentials/processes/) — signals, `SIGTERM` versus `SIGKILL`, and exit codes on Linux

### Related Articles

- [Building and Running Your Image](build_and_run.md) — the run command and env-var setup this article debugs
- [Writing Your First Dockerfile](first_dockerfile.md) — the non-root `USER` setup behind the permission-crash scenario
