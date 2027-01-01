# Where `release.sh` builds Bloodthrall for Linux. Nothing of it goes into the release but the programs.
FROM ubuntu:24.04
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates curl git clang >/dev/null
ENV HOME=/build
WORKDIR /build
RUN curl --proto '=https' -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
# For the window: its library needs clang 19, and wgpu-native to draw with Vulkan.
RUN apt-get install -y -qq --no-install-recommends clang-19 unzip pkg-config \
  libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev >/dev/null
ARG TARGETARCH
RUN set -eu; cd /tmp; \
  case $TARGETARCH in \
    arm64) name=aarch64 sum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;; \
    amd64) name=x86_64 sum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;; \
  esac; \
  curl --proto '=https' -fsSL -o wgpu.zip https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$name-release.zip; \
  echo "$sum  wgpu.zip" | sha256sum -c - >/dev/null; \
  unzip -q wgpu.zip -d wgpu; \
  cp -R wgpu/include/* /usr/local/include/; \
  cp wgpu/lib/libwgpu_native.a /usr/local/lib/; \
  rm -r wgpu wgpu.zip
