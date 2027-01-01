#!/bin/zsh -f
# The tests of `tests/run.py` and `desktop/tests/window.py` on Linux, in a container without network.
#   linux.sh <linux-arm64|linux-x86_64> [folder for the screenshots]
# It needs the files of `scripts/release.sh linux`. The one of the other processor is emulated.
set -eu
cd ${0:A:h:h:h}
name=$1 shots=${2:-}
from=$PWD/.blood/release/$name
platform=linux/${${name#linux-}/x86_64/amd64}
[[ -d $from/bloodthrall-desktop ]] || { print -u2 "Run scripts/release.sh linux first."; exit 1 }
docker build -q --platform $platform --build-arg BASE=bloodthrall-release:$name -t bloodthrall-tests:$name -f desktop/tests/linux.Dockerfile desktop/tests >/dev/null
# The sandbox of Bloodthrall needs to make namespaces, which Docker does not allow by itself.
flags=(--rm -i --network none --platform $platform --cap-add SYS_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined --security-opt systempaths=unconfined)
flags+=(-v $from/bloodthrall-desktop:/ready/bloodthrall-desktop:ro)
[[ -z $shots ]] || { mkdir -p $shots; flags+=(-v ${shots:A}:/shots -e SHOTS=/shots) }
git ls-files -co --exclude-standard -z | xargs -0 tar --no-xattrs --no-mac-metadata -cf - \
  | docker run $flags bloodthrall-tests:$name bash -euc '
    mkdir /build/src && tar -xf - -C /build/src && cd /build/src
    cp -R /ready/bloodthrall-desktop /build/
    cp /build/bloodthrall-desktop/Resources/bloodthrall/bloodthrall .
    # Here the numbers of the processes start from 1, as inside the sandbox, and one case needs to tell them apart.
    for _ in $(seq 300); do /bin/true; done
    python3 tests/run.py && sh desktop/tests/screen.sh python3 desktop/tests/window.py /build/bloodthrall-desktop/bin/Bloodthrall'
