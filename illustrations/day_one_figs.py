#!/usr/bin/env python3
"""Figures for the published Day One articles.

Every image name, size, version pin, port and exit code is the article's own.
The base-image stacks are drawn to the article's totals (~700 MB+ vs ~130 MB);
the layers inside them are labeled, not sized.

Usage:
    python3 illustrations/day_one_figs.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import BLUE, PURPLE, TEAL, YELLOW, arrow, card, code, curve, halo, node  # noqa: E402
from style3d import (AMBER, AMBER_LIGHT, GREEN, MUTED, RED, TEXT, box3d, common_defs,  # noqa: E402
                     panel, render_all, shade, svg, text)

IMG = HERE.parent / "docs" / "images"
GREY = "#718096"


def frame(w, h, title):
    return [common_defs(), panel(15, 15, w - 30, h - 30), text(w / 2, 48, title, 16, AMBER_LIGHT, weight="bold")]


def label(x, y, s, col, size=11, anchor="middle", **kw):
    return halo(text(x, y, s, size, col, anchor, **kw))


def diamond(parts, x, y, lines, col=YELLOW, rw=120, rh=46):
    parts.append(f'<path d="M{x},{y - rh} L{x + rw},{y} L{x},{y + rh} L{x - rw},{y} Z" fill="{shade(col, -0.6)}" '
                 f'stroke="{col}" stroke-width="2"/>')
    for k, ln in enumerate(lines):
        parts.append(text(x, y + 4 + (k - (len(lines) - 1) / 2) * 16, ln, 11, col, weight="bold"))


def box(parts, x, y, wd, title, sub, col, sub_code=False, hh=56):
    parts.append(card(x, y, wd, hh, col, 0.15))
    parts.append(text(x + wd / 2, y + 23, title, 13, col, weight="bold"))
    if sub:
        parts.append(code(x + wd / 2, y + 42, sub, TEXT, 11) if sub_code else
                     text(x + wd / 2, y + 42, sub, 11, MUTED, italic=True))


# what_is_a_container.md -----------------------------------------------------------------------------------------
def vm_vs_container():
    w, h = 900, 480
    parts = frame(w, h, "A VM brings its own kernel; a container borrows the host's")
    parts += box3d(90, 430, 720, 40, 36, "#4a5568")
    parts.append(text(470, 412, "Physical hardware", 13, TEXT, weight="bold"))
    # VM column
    parts.append(text(230, 92, "Virtual machine", 14, BLUE, weight="bold"))
    for k, (t, col, hh) in enumerate((("Hypervisor", GREY, 40), ("Full guest OS (own kernel)", BLUE, 90),
                                       ("Your app", GREEN, 46))):
        y = 370 - sum((40, 90, 46)[:k])
        parts += box3d(110, y, 240, 30, hh, shade(col, -0.45), shadow=False)
        parts.append(text(240, y - hh / 2 + 5, t, 12, TEXT, weight="bold"))
    # container column
    parts.append(text(670, 92, "Container", 14, GREEN, weight="bold"))
    parts += box3d(530, 370, 300, 30, 40, shade(PURPLE, -0.45), shadow=False)
    parts.append(text(690, 355, "Host kernel (shared)", 12, TEXT, weight="bold"))
    parts += box3d(560, 330, 240, 30, 36, shade(GREY, -0.3), shadow=False)
    parts.append(text(690, 317, "Container runtime", 12, TEXT, weight="bold"))
    parts += box3d(590, 294, 180, 30, 46, shade(GREEN, -0.45), shadow=False)
    parts.append(text(690, 276, "Your app", 12, TEXT, weight="bold"))
    parts.append(text(240, 150, "a whole computer, emulated", 11, MUTED, italic=True))
    parts.append(text(690, 196, "a process with walls around it", 11, MUTED, italic=True))
    parts.append(text(690, 214, "starts in milliseconds, weighs megabytes", 11, MUTED, italic=True))
    parts.append(text(240, 168, "boots in seconds, weighs gigabytes", 11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "Two stacks on the same physical hardware. A virtual machine runs your app on a full guest OS with its "
               "own kernel, on a hypervisor: a whole computer, emulated, that boots in seconds and weighs gigabytes. A "
               "container runs your app through a container runtime directly on the shared host kernel: a process with "
               "walls around it, that starts in milliseconds and weighs megabytes.")


def image_vs_container():
    w, h = 900, 400
    parts = frame(w, h, "One image on disk, any number of running containers")
    for k, t in enumerate(("app code", "dependencies", "base layer")):
        y = 290 - k * 44
        parts += box3d(70, y + 44 * 0 + 0, 200, 30, 40, shade(BLUE, -0.45 - k * 0.05), shadow=k == 0)
        parts.append(text(170, y - 15, t, 12, TEXT))
        _ = y
    parts.append(text(185, 140, "Image", 15, BLUE, weight="bold"))
    parts.append(text(185, 330, "read-only layers, on disk", 11, MUTED, italic=True))
    parts.append(f'<rect x="355" y="190" width="150" height="56" rx="10" fill="{shade(AMBER, -0.6)}" stroke="{AMBER}" '
                 f'stroke-width="2"/>')
    parts.append(code(430, 214, "docker run", AMBER_LIGHT, 13, weight="bold"))
    parts.append(text(430, 234, "the runtime", 11, MUTED, italic=True))
    parts.append(arrow(285, 218, 351, 218, AMBER, wdt=3))
    for k, y in enumerate((150, 290)):
        parts.append(curve(f"M507,218 C560,218 560,{y} 600,{y}", GREEN, wdt=2.5))
        parts.append(card(605, y - 50, 250, 100, GREEN, 0.1))
        parts.append(text(730, y - 26, f"Container {k + 1}", 13, GREEN, weight="bold"))
        parts.append(text(730, y - 6, "a running process", 11, TEXT))
        parts.append(f'<rect x="625" y="{y + 8}" width="210" height="26" rx="6" fill="{shade(YELLOW, -0.55)}" '
                     f'stroke="{YELLOW}" stroke-dasharray="4 3"/>')
        parts.append(text(730, y + 26, "its own writable layer", 11, YELLOW, italic=True))
    parts.append(text(w / 2, 372, "Delete a container and its writable layer goes with it; the image is untouched.", 12, TEXT))
    return svg(w, h, "\n".join(parts),
               "An image is a stack of read-only layers on disk: base layer, dependencies and app code. docker run "
               "hands it to the runtime, which can start any number of containers from it, each a running process "
               "with its own writable layer. Delete a container and its writable layer goes with it; the image is "
               "untouched.")


# getting_docker_running.md --------------------------------------------------------------------------------------
def per_os():
    w, h = 900, 420
    parts = frame(w, h, "Every route ends at a real Linux kernel")
    oses = ((150, "Linux", "native kernel, no VM needed", GREEN),
            (450, "macOS", "Colima or podman machine: a small Linux VM", BLUE),
            (750, "Windows", "WSL2: a real Linux distro under Windows", PURPLE))
    for x, t, note, col in oses:
        parts.append(card(x - 120, 82, 240, 70, col, 0.15))
        parts.append(text(x, 110, t, 15, col, weight="bold"))
        for k, ln in enumerate(note.split(": ")):
            parts.append(text(x, 130 + k * 15, ln + (":" if k == 0 and ": " in note else ""), 10, MUTED, italic=True))
        parts.append(curve(f"M{x},154 C{x},200 450,190 450,226", col, wdt=2.5))
    parts.append(card(330, 230, 240, 50, AMBER, 0.15))
    parts.append(code(450, 261, "docker / podman CLI", AMBER_LIGHT, 13, weight="bold"))
    parts.append(arrow(450, 282, 450, 318, AMBER, wdt=3))
    parts.append(f'<circle cx="450" cy="350" r="60" fill="url(#glow)"/>')
    parts += box3d(330, 378, 240, 30, 44, shade(TEAL, -0.45))
    parts.append(text(460, 362, "A real Linux kernel", 13, TEXT, weight="bold"))
    return svg(w, h, "\n".join(parts),
               "Three routes to the docker or podman CLI. Linux runs it on the native kernel with no VM needed. macOS "
               "uses Colima or podman machine, a small Linux VM managed from the CLI. Windows uses WSL2, a real Linux "
               "distribution running under Windows. Every route ends at a real Linux kernel.")


# overview.md ----------------------------------------------------------------------------------------------------
def two_paths():
    w, h = 900, 360
    parts = frame(w, h, "Day One: two shared steps, then the path that matches what you own")
    stations = ((100, 190, "What Is a Container,", "Really?", AMBER), (260, 190, "Getting Docker", "Running", AMBER))
    parts.append(f'<path d="M100,190 L260,190 C330,190 330,120 400,120 L640,120 C710,120 710,190 780,190" fill="none" '
                 f'stroke="{BLUE}" stroke-width="6" stroke-opacity="0.75" stroke-linecap="round"/>')
    parts.append(f'<path d="M100,190 L260,190 C330,190 330,260 400,260 L640,260 C710,260 710,190 780,190" fill="none" '
                 f'stroke="{PURPLE}" stroke-width="6" stroke-opacity="0.75" stroke-linecap="round"/>')
    for x, y, a, b, col in stations:
        parts += node(x, y, 18, col)
        parts.append(text(x, y + 38, a, 12, TEXT, weight="bold"))
        parts.append(text(x, y + 54, b, 12, TEXT, weight="bold"))
    parts.append(label(392, 106, "you own one app", BLUE, 11, "end", italic=True))
    parts.append(label(392, 290, "you own a monolith", PURPLE, 11, "end", italic=True))
    parts.append(card(400, 92, 240, 56, BLUE, 0.2))
    parts.append(text(520, 114, "Containerizing a Single App", 12, BLUE, weight="bold"))
    parts.append(text(520, 133, "Dockerfile · build and run · debug · share", 10, MUTED, italic=True))
    parts.append(card(400, 232, 240, 56, PURPLE, 0.2))
    parts.append(text(520, 254, "Breaking Up a Monolith", 12, PURPLE, weight="bold"))
    parts.append(text(520, 273, "why · seams · first slice · mixed state", 10, MUTED, italic=True))
    parts += node(780, 190, 22, GREEN)
    parts.append(text(780, 236, "Your app, in containers", 13, GREEN, weight="bold"))
    parts.append(text(780, 252, "both paths end here", 10, TEXT, italic=True))
    return svg(w, h, "\n".join(parts),
               "The Day One route. Everyone reads What Is a Container, Really? and Getting Docker Running. Then the "
               "path splits: if you own one app, Containerizing a Single App, covering the Dockerfile, build and run, "
               "debugging and sharing; if you own a monolith, Breaking Up a Monolith, covering why, seams, the first "
               "slice and the mixed state. Both paths end with the app running in containers.")


# app/first_dockerfile.md ----------------------------------------------------------------------------------------
def base_images():
    w, h = 900, 500
    parts = frame(w, h, "What you start FROM decides most of the image's size")
    scale = 300 / 574
    stacks = ((140, "FROM ubuntu:24.04", "574 MB", 574, (("Ubuntu base: shell, apt,", "coreutils (81 MB)", 0.14, GREY),
                                                       ("apt-installed Python and pip,", "plus compilers and headers", 0.85, RED),
                                                       ("your app", "", 0.01, GREEN)), RED),
              (560, "FROM python:3.14-slim", "149 MB", 149, (("trimmed Debian + Python,", "already built", 0.9, BLUE),
                                                             ("your app", "", 0.1, GREEN)), GREEN))
    base = 440
    for x, tag, size, mb, layers, col in stacks:
        y = base
        for t1, t2, frac, lc in layers:
            hh = max(26, mb * scale * frac)
            parts.append(f'<rect x="{x}" y="{y - hh}" width="220" height="{hh}" fill="{shade(lc, -0.5)}" stroke="{lc}" '
                         f'stroke-width="1.5"/>')
            parts.append(text(x + 110, y - hh / 2 + (0 if t2 else 4), t1, 11, TEXT, weight="bold"))
            if t2:
                parts.append(text(x + 110, y - hh / 2 + 16, t2, 10, TEXT, italic=True))
            y -= hh
        parts.append(code(x + 110, y - 30, tag, col, 13, weight="bold"))
        parts.append(text(x + 110, y - 12, size, 13, TEXT, weight="bold"))
    parts.append(f'<line x1="100" y1="{base}" x2="820" y2="{base}" stroke="{GREY}" stroke-width="2"/>')
    parts.append(text(450, 470, "Bars drawn to scale by total size. Every extra megabyte is pulled, stored, and scanned.",
                      11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "Two images drawn to scale. FROM ubuntu:24.04 with Python installed by apt, 574 MB: an 81 MB Ubuntu "
               "base with a shell, apt and coreutils, then Python and pip, which bring compilers and headers with "
               "them, then your app. FROM python:3.14-slim, 149 MB: a trimmed Debian base with Python already "
               "built, then your app. Every extra megabyte is pulled, stored and scanned.")


def layer_cache():
    w, h = 900, 470
    parts = frame(w, h, "You edit app.py: the cache survives until the first layer that changed")
    cols = ((60, "Dependencies copied first", (("FROM", True), ("COPY requirements.txt", True), ("RUN pip install", True),
                                                ("COPY . .", False), ("RUN useradd", False)), GREEN, "seconds"),
            (480, "Everything copied first", (("FROM", True), ("COPY . .", False),
                                              ("RUN pip install", False)), RED, "minutes"))
    for x, t, steps, col, cost in cols:
        parts.append(text(x + 180, 92, t, 14, col, weight="bold"))
        for k, (s, cached) in enumerate(steps):
            y = 110 + k * 58
            c = GREEN if cached else RED
            parts.append(f'<rect x="{x}" y="{y}" width="360" height="44" rx="8" fill="{shade(c, -0.6)}" stroke="{c}" '
                         f'stroke-width="2"{"" if cached else " stroke-dasharray=\"6 4\""}/>')
            parts.append(code(x + 16, y + 27, s, TEXT, 12, "start", weight="bold"))
            parts.append(text(x + 346, y + 27, "cached" if cached else "REBUILDS", 11, c, "end", weight="bold"))
        parts.append(text(x + 180, 425, f"rebuild after an edit: {cost}", 12, col, italic=True))
        if col == RED:
            parts.append(text(x + 180, 300, "pip reinstalls every dependency, every time", 11, RED, italic=True))
    parts.append(text(450, 450, "Order layers from least to most frequently changed.", 12, TEXT))
    return svg(w, h, "\n".join(parts),
               "The same edit to app.py against two Dockerfile orderings. With dependencies copied first: FROM, COPY "
               "requirements.txt and RUN pip install stay cached; only COPY . . and RUN useradd rebuild, in seconds. "
               "With everything copied first: FROM stays cached, but COPY . . rebuilds and so does RUN pip install, "
               "reinstalling every dependency every time, in minutes. Order layers from least to most frequently "
               "changed.")


# app/build_and_run.md -------------------------------------------------------------------------------------------
def port_publish():
    w, h = 900, 430
    parts = frame(w, h, "-p 127.0.0.1:8000:8000 opens a door from this machine into the container")
    parts.append(card(40, 170, 170, 56, BLUE, 0.15))
    parts.append(code(125, 194, "curl", BLUE, 13, weight="bold"))
    parts.append(code(125, 213, "localhost:8000", TEXT, 11))
    parts.append(f'<rect x="250" y="90" width="610" height="200" rx="14" fill="{GREY}" fill-opacity="0.06" '
                 f'stroke="{GREY}" stroke-dasharray="6 5"/>')
    parts.append(text(270, 112, "Host", 13, MUTED, "start", weight="bold"))
    parts.append(card(272, 168, 186, 60, AMBER, 0.2))
    parts.append(text(365, 192, "Host port 8000", 12, AMBER_LIGHT, weight="bold"))
    parts.append(code(365, 212, "-p 127.0.0.1:8000:8000", TEXT, 10))
    parts.append(f'<rect x="510" y="120" width="330" height="150" rx="12" fill="{GREEN}" fill-opacity="0.07" '
                 f'stroke="{GREEN}" stroke-width="2"/>')
    parts.append(text(675, 142, "Container network namespace", 12, GREEN, weight="bold"))
    parts.append(card(530, 168, 120, 60, TEAL, 0.15))
    parts.append(text(590, 194, "Port 8000", 12, TEAL, weight="bold"))
    parts.append(card(690, 162, 135, 72, GREEN, 0.15))
    parts.append(text(757, 186, "Your app", 12, GREEN, weight="bold"))
    parts.append(code(757, 206, "listening on", TEXT, 10))
    parts.append(code(757, 222, "0.0.0.0:8000", TEXT, 11))
    parts.append(arrow(212, 198, 268, 198, BLUE, wdt=3))
    parts.append(arrow(460, 198, 526, 198, AMBER, wdt=3))
    parts.append(label(489, 186, "forwarded", AMBER_LIGHT, 10, italic=True))
    parts.append(arrow(652, 198, 686, 198, TEAL, wdt=3))
    parts.append(card(530, 320, 300, 56, RED, 0.12))
    parts.append(text(680, 344, "Same container, run without -p", 12, RED, weight="bold"))
    parts.append(text(680, 362, "the port exists only inside; nothing routes in", 11, TEXT, italic=True))
    parts.append(curve("M125,228 C125,350 300,350 526,348", RED, dash="6 5", wdt=2.5))
    parts.append(label(300, 342, "no route in", RED, 11, weight="bold"))
    return svg(w, h, "\n".join(parts),
               "Publishing a port. curl localhost:8000 on your machine reaches host port 8000, claimed by -p "
               "127.0.0.1:8000:8000 for this machine only, which Docker forwards to port 8000 inside the container's network namespace, where your app "
               "listens on 0.0.0.0:8000. Run the same container without -p and the port exists only inside: nothing "
               "routes in.")


# app/debugging.md -----------------------------------------------------------------------------------------------
def triage():
    w, h = 900, 580
    parts = frame(w, h, "Container misbehaving? First decide which failure mode you have")
    parts.append(card(355, 76, 190, 40, RED, 0.15))
    parts.append(text(450, 101, "Container misbehaving", 12, RED, weight="bold"))
    parts.append(arrow(450, 118, 450, 132, AMBER))
    diamond(parts, 450, 176, ("docker ps", "shows it Up?"))
    parts.append(curve("M330,176 C250,176 250,230 250,252", RED, wdt=2.5))
    parts.append(label(285, 166, "no: Exited", RED, 11, weight="bold"))
    box(parts, 150, 256, 200, "docker ps -a", "read the exit code", RED)
    for k, (t, s1, s2) in enumerate((("Exit 1", "the app crashed:", "docker logs has the traceback"),
                                      ("Exit 137", "killed from outside:", "docker inspect: OOMKilled?"))):
        x = 40 + k * 230
        parts.append(curve(f"M250,314 C250,340 {x + 105},330 {x + 105},366", RED, wdt=2))
        parts.append(card(x, 370, 210, 72, RED, 0.1))
        parts.append(code(x + 105, 392, t, RED, 13, weight="bold"))
        parts.append(text(x + 105, 411, s1, 11, TEXT))
        parts.append(text(x + 105, 428, s2, 11, MUTED, italic=True))
    parts.append(curve("M570,176 C700,176 700,220 700,252", YELLOW, wdt=2.5))
    parts.append(label(640, 166, "yes, but nothing responds", YELLOW, 11, weight="bold"))
    diamond(parts, 700, 300, ("What does", "curl get?"), rw=100, rh=44)
    parts.append(curve("M600,300 C560,300 545,320 545,340", GREY, wdt=2.5, head=False))
    parts.append(f'<line x1="545" y1="340" x2="545" y2="508" stroke="{GREY}" stroke-width="2.5"/>')
    outs = (("reset / empty reply", "App bound to 127.0.0.1", "fix the listen address", BLUE, False),
            ("refused outright", "No or wrong -p mapping", "check the PORTS column", BLUE, False),
            ("still unclear", "docker exec -it … sh", "look from the inside", PURPLE, True))
    for k, (cond, t, s_, col, mono) in enumerate(outs):
        y = 356 + k * 64
        parts.append(arrow(545, y + 26, 566, y + 26, col, wdt=2))
        parts.append(card(570, y, 290, 56, col, 0.12))
        parts.append(text(586, y + 17, cond, 10, col, "start", italic=True, weight="bold"))
        parts.append(code(586, y + 35, t, TEXT, 12, "start", weight="bold") if mono else
                     text(586, y + 35, t, 12, TEXT, "start", weight="bold"))
        parts.append(text(586, y + 50, s_, 10, MUTED, "start", italic=True))
    return svg(w, h, "\n".join(parts),
               "Triage for a misbehaving container. Does docker ps show it Up? No, it exited: run docker ps -a and read "
               "the exit code. Exit 1 means the app crashed, and docker logs has the traceback; exit 137 means it was "
               "killed from outside, so check docker inspect for OOMKilled. Yes, but nothing responds: what does curl "
               "get? A reset or empty reply means the app is bound to 127.0.0.1, so fix the listen address; refused "
               "outright means no or the wrong -p mapping, so check the PORTS column; still unclear, docker exec -it "
               "into a shell and look from the inside.")


# app/sharing_with_your_team.md ----------------------------------------------------------------------------------
def registry():
    w, h = 900, 400
    parts = frame(w, h, "Push once to a registry; everyone pulls the same bytes")
    parts.append(card(40, 180, 200, 60, BLUE, 0.15))
    parts.append(text(140, 204, "Your machine", 13, BLUE, weight="bold"))
    parts.append(code(140, 224, "docker push", TEXT, 12))
    parts.append(arrow(242, 210, 330, 210, BLUE, wdt=3))
    parts.append(f'<circle cx="440" cy="210" r="90" fill="url(#glow)"/>')
    parts += box3d(370, 245, 140, 40, 70, shade(AMBER, -0.45))
    parts.append(text(454, 196, "Registry", 14, TEXT, weight="bold"))
    parts.append(code(454, 218, "my-api:1.0", AMBER_LIGHT, 12, weight="bold"))
    parts.append(text(440, 290, "tag 1.0 points to digest sha256:9f8e…", 11, TEXT, italic=True))
    parts.append(text(440, 307, "the digest always means these exact bytes", 11, TEXT, italic=True))
    for k, (t, s, col) in enumerate((("Teammate", "docker pull", GREEN), ("CI pipeline", "docker pull", TEAL),
                                     ("Future platform", "pulls by digest", PURPLE))):
        y = 110 + k * 100
        parts.append(curve(f"M545,210 C600,210 600,{y + 30} 650,{y + 30}", col, wdt=2.5))
        parts.append(card(655, y, 200, 60, col, 0.15))
        parts.append(text(755, y + 24, t, 13, col, weight="bold"))
        parts.append(code(755, y + 44, s, TEXT, 11) if s.startswith("docker") else text(755, y + 44, s, 11, TEXT, italic=True))
    return svg(w, h, "\n".join(parts),
               "Sharing an image. You docker push my-api:1.0 from your machine to a registry, where the tag 1.0 "
               "points to a digest, sha256:9f8e and so on; the digest always means these exact bytes, though the tag "
               "could be moved. A teammate and a CI pipeline docker pull it, and a future platform pulls it by digest.")


# monolith/*.md --------------------------------------------------------------------------------------------------
def two_problems():
    w, h = 900, 400
    parts = frame(w, h, "One mandate hides two problems, and they have different fixes")
    parts.append(card(330, 76, 240, 56, AMBER, 0.2))
    parts.append(text(450, 100, "The mandate:", 13, AMBER_LIGHT, weight="bold"))
    parts.append(text(450, 119, "get the monolith off VMs", 12, TEXT))
    for x, col, p1, p2, s1, s2 in ((230, BLUE, "Problem 1: leave the VMs", "patching, provisioning, drift",
                                    "Containerize the monolith as-is", "solved today"),
                                   (670, PURPLE, "Problem 2: independent scaling,", "deploys, and blast radius",
                                    "Find real seams first", "the next article")):
        parts.append(curve(f"M450,134 C450,170 {x},160 {x},186", col, wdt=2.5))
        parts.append(card(x - 170, 190, 340, 60, col, 0.15))
        parts.append(text(x, 214, p1, 13, col, weight="bold"))
        parts.append(text(x, 234, p2, 11, MUTED, italic=True))
        parts.append(arrow(x, 252, x, 290, col, wdt=2.5))
        parts.append(card(x - 150, 294, 300, 56, GREEN if col == BLUE else YELLOW, 0.15))
        parts.append(text(x, 318, s1, 13, TEXT, weight="bold"))
        parts.append(text(x, 337, s2, 11, GREEN if col == BLUE else YELLOW, italic=True))
    return svg(w, h, "\n".join(parts),
               "The mandate to get the monolith off VMs splits into two problems. Problem 1, leaving the VMs, with "
               "their patching, provisioning and drift, is solved today by containerizing the monolith as-is. Problem "
               "2, independent scaling, deploys and blast radius, requires finding real seams first, the subject of "
               "the next article.")


def seam_test():
    w, h = 900, 470
    parts = frame(w, h, "Is this folder a service? Two signals decide")
    parts.append(card(60, 80, 220, 50, GREY, 0.15))
    parts.append(text(170, 102, "Candidate seam", 13, TEXT, weight="bold"))
    parts.append(text(170, 120, "a folder, a module", 11, MUTED, italic=True))
    parts.append(arrow(170, 132, 170, 150, AMBER))
    diamond(parts, 170, 200, ("Signal 1:", "owns its own data?"), rw=130, rh=48)
    parts.append(arrow(302, 200, 520, 200, RED, wdt=2.5))
    parts.append(label(410, 190, "no: queries other modules' tables", RED, 11, weight="bold"))
    box(parts, 525, 172, 330, "Distributed-monolith risk", "refactor to events first", RED)
    parts.append(arrow(170, 250, 170, 284, GREEN, wdt=2.5))
    parts.append(label(185, 272, "yes", GREEN, 11, "start", weight="bold"))
    diamond(parts, 170, 340, ("Clears one more: ownership,", "failure isolation,", "or load shape?"), rw=150, rh=56)
    parts.append(arrow(322, 340, 520, 340, GREEN, wdt=2.5))
    parts.append(label(410, 330, "yes", GREEN, 11, weight="bold"))
    parts.append(f'<circle cx="690" cy="340" r="70" fill="url(#glow)"/>')
    box(parts, 525, 312, 330, "Real seam", "a candidate for the first slice", GREEN)
    parts.append(arrow(170, 398, 170, 418, GREY, wdt=2))
    parts.append(card(60, 420, 220, 36, GREY, 0.12))
    parts.append(text(170, 443, "no: leave it in the monolith, for now", 11, MUTED, italic=True))
    return svg(w, h + 10, "\n".join(parts),
               "Testing a candidate seam, a folder or a module. Signal 1: does it own its own data? No, it queries "
               "other modules' tables: distributed-monolith risk, so refactor to events first. Yes: does it clear at "
               "least one more signal, change ownership, failure isolation or load shape? Yes: a real seam, a "
               "candidate for the first slice. No: leave it in the monolith, for now.")


def beside():
    w, h = 900, 400
    parts = frame(w, h, "The first slice runs beside the monolith; it takes over only after parity")
    parts.append(f'<circle cx="80" cy="220" r="22" fill="url(#eball)"/>')
    parts.append(text(80, 262, "Users", 12, TEXT, weight="bold"))
    parts.append(arrow(104, 220, 186, 220, AMBER, wdt=3))
    parts += box3d(190, 280, 220, 40, 120, shade(BLUE, -0.45))
    parts.append(text(314, 196, "Monolith", 15, TEXT, weight="bold"))
    parts.append(text(300, 222, "still serves everything", 11, TEXT))
    parts.append(text(300, 240, "old notifications code intact", 11, MUTED, italic=True))
    parts += box3d(620, 280, 180, 40, 90, shade(GREEN, -0.45))
    parts.append(text(718, 214, "Notifications", 13, TEXT, weight="bold"))
    parts.append(text(718, 232, "slice", 13, TEXT, weight="bold"))
    parts.append(text(710, 256, "own image, own container", 10, MUTED, italic=True))
    parts.append(arrow(450, 190, 612, 190, GREEN, wdt=3))
    parts.append(label(530, 178, "events / API calls", GREEN, 11, weight="bold"))
    parts.append(curve("M700,292 C700,350 330,350 300,292", YELLOW, dash="6 5", wdt=2.5))
    parts.append(label(500, 352, "takes over the responsibility only after parity is proven", YELLOW, 11, italic=True))
    return svg(w, h, "\n".join(parts),
               "The first slice beside the monolith. Users still reach the monolith, which still serves everything "
               "with its old notifications code intact. It publishes events or calls the API of the new notifications "
               "slice, which runs in its own image and container. The slice takes over the responsibility only after "
               "parity is proven.")


def estate():
    w, h = 900, 460
    parts = frame(w, h, "The mixed estate: every arrow has a contract, every box a pinned version")
    parts.append(f'<circle cx="90" cy="250" r="22" fill="url(#eball)"/>')
    parts.append(text(90, 292, "Users", 12, TEXT, weight="bold"))
    parts.append(arrow(114, 250, 196, 250, AMBER, wdt=3))
    parts += box3d(200, 300, 180, 40, 100, shade(BLUE, -0.45))
    parts.append(text(304, 236, "Monolith (core)", 13, TEXT, weight="bold"))
    parts.append(code(296, 262, "pinned 2.4", AMBER_LIGHT, 12))
    svcs = ((150, "notifications", "1.3", "sync call + timeout + fallback", PURPLE, False),
            (270, "reporting", "0.9", "events", TEAL, True),
            (390, "exports", "2.1", "sync call + timeout + fallback", PURPLE, False))
    for y, n, v, how, col, ev in svcs:
        parts.append(curve(f"M415,{250 + (y - 270) * 0.25} C520,{250 + (y - 270) * 0.25} 520,{y} 616,{y}", col, wdt=2.5,
                           dash="8 5" if ev else ""))
        parts.append(label(518, y - 10 if y < 270 else y + 18 if y > 270 else y - 10, how, col, 10, italic=True))
        parts.append(card(620, y - 28, 220, 56, col, 0.15))
        parts.append(text(730, y - 6, n, 13, col, weight="bold"))
        parts.append(code(730, y + 14, f"pinned {v}", AMBER_LIGHT, 11))
    parts.append(card(200, 360, 220, 46, GREY, 0.12))
    parts.append(text(310, 380, "Service map, kept current", 12, TEXT, weight="bold"))
    parts.append(text(310, 397, "describes every box and arrow", 10, MUTED, italic=True))
    parts.append(text(w / 2, 432, "Synchronous calls get a timeout and a fallback; reporting only listens for events.", 11,
                      MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "The estate during a partial migration. Users reach the core monolith, pinned at 2.4. It calls "
               "notifications, pinned 1.3, and exports, pinned 2.1, synchronously, each call with a timeout and a "
               "fallback; it sends events to reporting, pinned 0.9. A service map, kept current, describes every box "
               "and arrow.")


FIGURES = {
    "what_is_a_container": {"vm_vs_container.svg": vm_vs_container, "image_vs_container.svg": image_vs_container},
    "getting_docker_running": {"per_os.svg": per_os},
    "day_one_overview": {"two_paths.svg": two_paths},
    "first_dockerfile": {"base_images.svg": base_images, "layer_cache.svg": layer_cache},
    "build_and_run": {"port_publish.svg": port_publish},
    "debugging": {"triage.svg": triage},
    "sharing_with_your_team": {"registry.svg": registry},
    "why_it_has_to_move": {"two_problems.svg": two_problems},
    "finding_the_seams": {"seam_test.svg": seam_test},
    "first_slice": {"beside.svg": beside},
    "living_with_partial_migration": {"estate.svg": estate},
}

if __name__ == "__main__":
    for folder, figs in FIGURES.items():
        render_all(figs, IMG / folder)
