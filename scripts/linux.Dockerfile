# Where `release.sh` builds Bloodthrall for Linux. Nothing of it goes into the release but the program.
FROM ubuntu:24.04
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates curl git clang >/dev/null
ENV HOME=/build
WORKDIR /build
RUN curl --proto '=https' -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
