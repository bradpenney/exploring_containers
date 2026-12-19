---
date: "2026-07-14 10:15"
title: "Sharing It With Your Team via a Container Registry"
description: "Share a container image through a registry: name and tag it, log in with a token, push and pull, and pin the exact image by digest rather than by a tag that can move."
---

# Sharing It With Your Team

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive:</span> [Containerizing a Single App](first_dockerfile.md){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-package-variant-closed: __Containerizing a Single App__ — step 4 of 4

        ---

        ← [Debugging a Container That Won't Behave](debugging.md) · **you are here** · *(last step)* →

        [Start the deep dive →](first_dockerfile.md)

    </div>
<!-- PATHWAY_ROADMAP:END -->

An image that builds and runs on one laptop is still invisible to a team, a CI pipeline or a platform. `docker save` can write an image to a file, but passing files around isn't a workflow. The standard answer is a **registry**: a server that stores images and serves them on request, as a Git remote does for a repository. An image is pushed up once, and anyone with access pulls the same bytes back down.

<figure markdown>
![Sharing an image. You docker push my-api:1.0 from your machine to a registry, where the tag is immutable: 1.0 always means these bytes. A teammate and a CI pipeline docker pull it, and a future platform pulls the same bytes.](../../images/sharing_with_your_team/registry.svg){ width="900" }
<figcaption>One push; every consumer pulls the same bytes, identified exactly by the digest.</figcaption>
</figure>

## Tagging With Intent

Before an image can be pushed, its name has to say where it's going and which version it is. `docker tag` adds a second name to an existing image:

``` bash title="Name the Image for a Registry"
docker tag my-api:1.0 docker.io/yourusername/my-api:1.0
```

The full name reads `<registry>/<namespace>/<image>:<tag>`: the registry's address (`docker.io` is Docker Hub), the account or organization that owns the repository, the image's name, and the version. Docker fills in `docker.io` when the registry is left out, but writing it keeps the name unambiguous, and Podman needs it: Podman names a locally built image `localhost/my-api`, and wouldn't know where to push a short name.

!!! warning "Tags Can Move; Digests Can't"
    A tag is a label that points at an image, and whoever can push can point it somewhere else: pushing a new build as `1.0` replaces what `1.0` means for everyone who pulls it afterward. `:latest` is the extreme case, since it moves with every push. So push each build under a new version (`1.0`, `1.1`, or the Git commit it was built from) and never reuse one. Some registries, such as Amazon ECR and Harbor, can be set to refuse overwriting a tag. What can't move is the image's **digest**, a SHA-256 hash of its contents, shown when you push. `docker pull docker.io/yourusername/my-api@sha256:9f8e…` always gets exactly those bytes, which is why production deployments refer to images by digest.

## Pushing the Image

⚠️ **Caution (Publishes to a Remote Registry):**

``` bash title="Log In, Then Push"
docker login docker.io -u yourusername    # (1)!
# Password:

docker push docker.io/yourusername/my-api:1.0
# The push refers to repository [docker.io/yourusername/my-api]
# a1b2c3d4e5f6: Pushed
# 1.0: digest: sha256:9f8e7d6c... size: 1573
```

1. At the password prompt, paste a personal access token created in the registry's account settings, not your account password. A token can be limited (to read and write, without account access, for example) and revoked on its own if it leaks. In a script or pipeline, `--password-stdin` reads the token from standard input, so it never appears in the command line or shell history.

Only layers the registry doesn't already have are uploaded. The `python:3.14-slim` base layers are already on Docker Hub, so the push sends little more than the layers unique to the app.

!!! info "Docker Hub or a Company Registry"
    Docker Hub is used here because anyone can create a free account to practice on. At work, images usually go to a **private registry** the organization runs or rents (Harbor, GitHub Container Registry, a cloud provider's registry). The commands are the same with a different address: `docker tag my-api:1.0 registry.example.com/team/my-api:1.0`, then push that name.

## Pulling It Somewhere Else

On a teammate's machine, in CI, or on a platform, the image now arrives with one command:

✅ **Safe (Read-Only):**

``` bash title="Pull the Image Anywhere"
docker pull docker.io/yourusername/my-api:1.0
docker run -d -p 127.0.0.1:8000:8000 --env-file .env.local docker.io/yourusername/my-api:1.0
```

No source code changed hands. The image is exactly what was built and tested, because an [image is read-only](../what_is_a_container.md#image-vs-container-the-blueprint-and-the-building) and its digest identifies those bytes. Settings and secrets still have to be supplied where it runs, as in [Building and Running Your Image](build_and_run.md#passing-in-what-the-image-shouldnt-contain).

!!! info "Where This Push Leads in a Real Pipeline"
    Like `docker build`, this `docker push` usually runs in a CI pipeline rather than by hand. [Your Flux Workflow](https://gitops.bradpenney.io/day_one/your_flux_workflow/) on Exploring GitOps follows the image from there into a Kubernetes cluster, in a setup where *two* artifacts go to the registry: the image just pushed, and a separate package of the Kubernetes configuration that names which image to run. Flux, the deployment tool, watches the second one.

## Proving What You Pushed

A registry hands out whatever it holds, so the people who pull an image eventually want two assurances: that it contains no known vulnerabilities, and that it really came from your build. Two practices provide them, and they're normally added to the CI pipeline rather than run by hand:

- **Scanning** compares the packages inside an image with databases of known vulnerabilities. Trivy, an open-source scanner, does it with `trivy image docker.io/yourusername/my-api:1.0`, and a pipeline can refuse to push an image with serious findings. A smaller base image, as in [Writing Your First Dockerfile](first_dockerfile.md#choosing-a-base-image-you-dont-need-an-operating-system), means fewer findings to begin with.
- **Signing** attaches a cryptographic signature to the image's digest, so anyone pulling it can check it was built by your pipeline and hasn't been replaced. [Sigstore's `cosign`](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) is the common tool, and platforms such as Flux and Kubernetes admission controllers can refuse images whose signatures don't check out.

## Watch Out For

Three mistakes are common enough to check for every time:

- **Pushing to a public repository by accident.** A Docker Hub repository created by a push gets the account's default privacy, which can be public (Docker Hub's **Settings > Default privacy** shows it). Check before pushing anything containing proprietary code, and use a private repository or your organization's registry for anything not meant to be public.
- **Taking a successful push to mean a working image.** The registry stores images; it doesn't test them. Pull it somewhere fresh and run it before announcing it. A setting that exists only in your own `.env.local` is an easy way to ship an image that works only for you.
- **Pushing secrets because the repository is private.** Private repositories still have members, get misconfigured and get copied. The [rule from the first Dockerfile](first_dockerfile.md#watch-out-for), no secrets in the image, has no exception for private destinations.

## Practice Exercises

??? question "Exercise 1: Tag and Push a Real Version"
    A bug in `my-api`, previously pushed as `1.0`, is fixed. Push the fix as a new version without overwriting `1.0`.

    ??? tip "Solution"
        ``` bash title="Build, Tag, Push a New Version"
        docker build -t my-api:1.1 .
        docker tag my-api:1.1 docker.io/yourusername/my-api:1.1
        docker push docker.io/yourusername/my-api:1.1
        ```

        `1.0` still points at the same image, so anyone using it is unaffected, and `1.1` is a separate version that can be pulled or rolled back from. That only holds because the fix went out under a new tag: pushing it as `1.0` would have silently changed what `1.0` means.

??? question "Exercise 2: Reproduce It Cleanly"
    Show the image is really shareable: remove the local container and image, then pull and run it from the registry alone.

    ??? tip "Solution"
        ``` bash title="Remove Local Copies"
        docker stop my-api-dev
        docker rm my-api-dev
        docker rmi my-api:1.0 docker.io/yourusername/my-api:1.0

        docker pull docker.io/yourusername/my-api:1.0
        docker run -d -p 127.0.0.1:8000:8000 --env-file .env.local --name my-api-dev docker.io/yourusername/my-api:1.0
        curl http://localhost:8000/health
        ```

        `docker rmi` takes both names, because the image was tagged twice. If the app answers with nothing local but the `.env.local` settings, the image doesn't depend on anything specific to your machine.

## Quick Recap

| Command | What It Does |
|---------|---------------|
| `docker tag src:tag registry/namespace/name:tag` | Adds a full registry name to an existing image |
| `docker login registry -u user` | Authenticates to a registry, with an access token as the password |
| `docker push` | Uploads an image (its new layers) to a registry |
| `docker pull` | Downloads an image from a registry |
| `name@sha256:…` | Refers to one exact image by digest; tags can be moved |

## What's Next

For a large application on VMs rather than a single service, the monolith path starts at [Why the Monolith Has to Move](../monolith/why_it_has_to_move.md).

## Further Reading

### Official Documentation

- [Docker Hub Documentation](https://docs.docker.com/docker-hub/) — repositories, visibility settings, access tokens
- [`docker push` Reference](https://docs.docker.com/reference/cli/docker/image/push/)
- [Docker Hub: Personal access tokens](https://docs.docker.com/security/access-tokens/) — creating and revoking tokens for `docker login`
- [Trivy](https://trivy.dev/) — the open-source vulnerability scanner
- [Sigstore: Signing containers](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) — `cosign` signing and verification

### Related Learning

- [Your Flux Workflow](https://gitops.bradpenney.io/day_one/your_flux_workflow/) — what automates the push you just did by hand, and the config-repo artifact that actually gets deployed

### Related Articles

- [Writing Your First Dockerfile](first_dockerfile.md) — the secrets-out-of-the-image rule this article extends to shared registries
- [Day One Overview](../overview.md) — see both Day One pathways
