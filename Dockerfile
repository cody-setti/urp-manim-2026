# BUILD manim-sandbox
# > A Docker image meant for rendering and displaying Manim code utilizing GPU acceleration
# > regardless of display protocol (X11 or Wayland) and the host machine's GPU make.

# Use ManimCE's (latest stable) official manim image as a base.
FROM manimcommunity/manim:stable

# Switch to container's root to install system-level packages.
USER root

RUN \
    # Synchronize package list with the remote to prevent 'package not found' errors.
    apt-get update \
    # Install the packages.
    && apt-get install --assume-yes --no-install-recommends \
        # Preview rendered .mp4 files from inside the container.
        mpv \
    # Clean up the package list cache to keep the image size small.
    && rm --recursive --force /var/lib/apt/lists/*

# Upgrade pip and Manim to the latest release (the base image may lag behind).
RUN python -m pip install --no-cache-dir --upgrade pip manim

RUN set -eux; \
    # Provide generic symlinks so Python (ModernGL) can find the GL/EGL/GLX runtimes.
    # This spares the installation of heavy -dev packages.
    libdir="/usr/lib/$(uname --machine)-linux-gnu"; \
    ln --symbolic "${libdir}/libGL.so.1"  "${libdir}/libGL.so"; \
    ln --symbolic "${libdir}/libEGL.so.1" "${libdir}/libEGL.so"; \
    ln --symbolic "${libdir}/libGLX.so.0" "${libdir}/libGLX.so"; \
    # Hijack xdg-open, which is what Manim's --preview shells out to, so that it always
    # hands the file to mpv. /usr/local/bin precedes /usr/bin on PATH, so this wins.
    printf '%s\n' '#!/bin/sh' 'exec mpv "$@"' > /usr/local/bin/xdg-open; \
    chmod +x /usr/local/bin/xdg-open

# Switch to a non-root user for security.
# 'manimuser' is the default user in ManimCE's image.
USER manimuser
