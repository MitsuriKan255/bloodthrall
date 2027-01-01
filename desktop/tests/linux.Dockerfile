# Where the programs for Linux are tested, over the image that builds them: a screen in memory, a
# driver that draws with the processor, and what a desktop has.
ARG BASE
FROM $BASE
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
  bubblewrap python3 procps xvfb xauth openbox xdotool mesa-vulkan-drivers libvulkan1 vulkan-tools fonts-dejavu-core fonts-liberation \
  libsecret-tools gnome-keyring dbus-x11 zenity libnotify-bin xdg-utils xclip desktop-file-utils weston >/dev/null
# As somebody who is not root, like everybody.
RUN useradd -M -d /build -s /bin/bash tester && chown -R tester /build
USER tester
