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
[[ $name == linux-${$(uname -m)/aarch64/arm64} ]] && emulated=no || emulated=yes
flags+=(-e EMULATED=$emulated -v $from/bloodthrall-desktop:/ready/bloodthrall-desktop:ro)
[[ -z $shots ]] || { mkdir -p $shots; flags+=(-v ${shots:A}:/shots -e SHOTS=/shots) }
git ls-files -co --exclude-standard -z | xargs -0 tar --no-xattrs --no-mac-metadata -cf - \
  | docker run $flags bloodthrall-tests:$name bash -euc '
    mkdir /build/src && tar -xf - -C /build/src && cd /build/src
    cp -R /ready/bloodthrall-desktop /build/
    cp /build/bloodthrall-desktop/Resources/bloodthrall/bloodthrall .
    # Here the numbers of the processes start from 1, as inside the sandbox, and one case needs to tell them apart.
    for _ in $(seq 300); do /bin/true; done
    # An emulated processor has no filter of system calls, and then the sandbox rightly does not open:
    # these copies go without it. `blood run` does not work there either, nor looking at the other processes,
    # so the cases that need them are left out. Run those on a real one.
    cases= windows=
    if [ "$EMULATED" = yes ]; then
      echo "EMULATED: the sandbox is tested without its filter of system calls, and no program is run with blood run."
      sed -i "s/ --seccomp 11//" share/sandbox-linux /build/bloodthrall-desktop/Resources/bloodthrall/share/sandbox-linux
      cases=$(python3 -c "import sys; sys.path.insert(0, \"tests\"); import run
print(*[c.__name__ for c in run.CASES if c.__name__ not in sys.argv[1:]])" a_hostile_program typing_in_the_terminal run_in_the_conversation run_from_the_launcher stop_a_running_program app_approves_nothing_else app_stops_everything updates no_internet_for_programs internet_for_programs)
      windows="builds_a_program denies permissions two_providers first_steps turns_on_a_skill packaged a_linux_desktop"
    fi
    python3 tests/run.py $cases && sh desktop/tests/screen.sh python3 desktop/tests/window.py /build/bloodthrall-desktop/bin/Bloodthrall $windows'
