# syntax=docker/dockerfile:1
FROM scratch AS anycubic
ADD --chmod=644 --checksum=sha256:fdb134a4e11fad7e795c8d425520ce1305321ccc0bf1375a651a1513f8854678 https://cdn-universe-slicer.anycubic.com/prod/pool/main/a/anycubicslicernext/AnycubicSlicerNext_linux-v2.0.0.6-20261030105113.deb /anycubic-slicer-next.deb

FROM ubuntu:24.04 AS slicers
ADD --chmod=755 --checksum=sha256:d12fb8c8eac1aecd2dfb6377acd48f994f8fa439ed5292fa532dd82880f029fd https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v2.4.2/OrcaSlicer_Linux_AppImage_Ubuntu2404_V2.4.2.AppImage /tmp/orca.AppImage
ADD --chmod=755 --checksum=sha256:2b5117e22d04a3a27bcdfc5a873c55d28ff3b7ce9721946de1f134fa97d2cc06 https://github.com/Snapmaker/OrcaSlicer/releases/download/v2.4.1/Snapmaker_Orca_Linux_AppImage_Ubuntu2404_V2.4.1.AppImage /tmp/snapmaker.AppImage
ADD --chmod=755 --checksum=sha256:ceada41e14bb6ef1ff67281e160bcd01894957b22bbcf3455ca8b14e70618fe6 https://github.com/ratdoux/OrcaSlicer-FullSpectrum/releases/download/v0.9.14/Snapmaker_Orca_Linux_AppImage_Ubuntu2404_V0.9.14.AppImage /tmp/full.AppImage
WORKDIR /tmp
RUN ./orca.AppImage --appimage-extract >/dev/null \
    && mv squashfs-root /opt/orca \
    && ./snapmaker.AppImage --appimage-extract >/dev/null \
    && mv squashfs-root /opt/snapmaker \
    && ./full.AppImage --appimage-extract >/dev/null \
    && mv squashfs-root /opt/fullspectrum \
    && chmod -R a+rX /opt/orca /opt/snapmaker /opt/fullspectrum

FROM ubuntu:24.04 AS tools
RUN --mount=from=anycubic,source=/anycubic-slicer-next.deb,target=/tmp/anycubic-slicer-next.deb \
    apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        fonts-liberation libgl1-mesa-dri libglu1-mesa libopengl0 libsm6 \
        libwebkit2gtk-4.1-0 openscad python3-venv xauth xvfb /tmp/anycubic-slicer-next.deb \
    && rm -rf /var/lib/apt/lists/*
COPY --from=slicers /opt/ /opt/
RUN useradd --create-home studio && openscad --version && test -x /usr/bin/AnycubicSlicerNext
ENV LIBGL_ALWAYS_SOFTWARE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
USER studio
COPY *.py *.scad *.md ./
COPY web/ web/
COPY export/ export/
COPY views/ views/
EXPOSE 18769
CMD ["xvfb-run", "-a", "python3", "server.py", "--host", "0.0.0.0"]
