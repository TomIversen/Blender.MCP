FROM ubuntu:24.04 AS download
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl xz-utils
WORKDIR /tmp
ARG BLENDER_VERSION
ARG BLENDER_SHA256
RUN curl -fsSL --retry 4 -o blender.tar.xz https://download.blender.org/release/Blender5.2/blender-${BLENDER_VERSION}-linux-x64.tar.xz \
 && echo "${BLENDER_SHA256}  blender.tar.xz" | sha256sum -c - \
 && mkdir /opt/blender && tar -xJf blender.tar.xz -C /opt/blender --strip-components=1

FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends \
    libx11-6 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libxrender1 libxrandr2 \
    libxcursor1 libsm6 libgl1 libegl1 libwayland-client0 libdbus-1-3 libgomp1 \
    libfontconfig1 fonts-dejavu-core libpulse0 libasound2t64 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=download /opt/blender /opt/blender
ENV PATH="/opt/blender:${PATH}" HOME=/tmp NVIDIA_DRIVER_CAPABILITIES=compute,utility
RUN blender -b --factory-startup --version
WORKDIR /workspace
ENTRYPOINT ["blender", "-b", "--factory-startup", "--python-exit-code", "1"]
