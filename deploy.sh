#!/usr/bin/env bash
# Server side of a deploy: install, restart, check.
#
# Usage: ./deploy.sh             install the binary ./build.sh staged on the desktop
#        ./deploy.sh --build     build it here instead (pull, compile, warm; slow)
#        ./deploy.sh --rollback  put the previous binary back
#
# After the restart, /version must report the new build and the main pages must
# load. If not, the previous binary is put back, so a bad deploy undoes itself.

set -euo pipefail

mode="${1:-}"
case "$mode" in
"" | --build | --rollback) ;;
*) sed -n '4,6p' "$0" | sed 's/^# //' >&2; exit 2 ;;
esac

cd "$(dirname "$(realpath "$0")")"
service=portfolio-site.service
live=./portfolio-site
prev=./portfolio-site.prev

systemctl cat "$service" >/dev/null 2>&1 || { echo "error: no $service here; deploy.sh runs on the server" >&2; exit 1; }

# The unit must run the binary this script installs, or a restart relaunches
# whatever it points at instead.
if ! systemctl show -p ExecStart --value "$service" | grep -q "path=$PWD/portfolio-site ;"; then
    echo "error: $service does not run $PWD/portfolio-site. Point it there:" >&2
    echo "  sudo sed -i 's#^ExecStart=.*#ExecStart=$PWD/portfolio-site#' /etc/systemd/system/$service" >&2
    echo "  sudo systemctl daemon-reload" >&2
    exit 1
fi

step() { printf '\n== %s\n' "$*"; }

# Copy, then rename, so the binary is never half-written.
put() { cp -p "$1" "$2.tmp" && mv -f "$2.tmp" "$2"; }

install() {
    if cmp -s "$1" "$live"; then
        echo "already live; nothing to deploy"
        exit 0
    fi
    # Run and install a fresh local copy, never the staged file itself: the
    # desktop wrote that one over NFS, and the NFS server keeps a file it
    # wrote open for a while after, so executing it fails "Text file busy".
    local new="$live.new" out
    cp -p "$1" "$new"
    # A binary from a newer system can need a newer glibc than this one has.
    # Any unknown subcommand prints its usage, so that proves it runs.
    out="$("$new" help 2>&1 || true)"
    if [[ "$out" != *"usage:"* ]]; then
        rm -f "$new"
        echo "error: $1 does not run on this machine. It said:" >&2
        printf '%s\n' "${out:-(nothing)}" | head -5 >&2
        exit 1
    fi
    put "$live" "$prev"
    mv -f "$new" "$live"
    echo "installed $1"
}

# The build id /version reports: the newest mtime, in hex seconds, of the
# binary and static/'s top-level entries (same rule as views::build_id).
build_id() {
    printf '%x' "$( { stat -c %Y "$live"; find static -mindepth 1 -maxdepth 1 -printf '%T@\n'; } | cut -d. -f1 | sort -n | tail -1)"
}

restart_and_check() {
    step "restart"
    sudo systemctl restart "$service"
    local want got="" path code ok=0
    want="$(build_id)"
    for _ in $(seq 20); do
        got="$(curl -fsS --max-time 2 http://127.0.0.1:3000/version 2>/dev/null || true)"
        [[ "$got" == "$want" ]] && break
        sleep 0.5
    done
    if [[ "$got" != "$want" ]]; then
        echo "error: /version answered '${got:-nothing}', expected '$want'" >&2
        return 1
    fi
    echo "up, build $got"
    for path in / /about /people /all /recent /work; do
        code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "http://127.0.0.1:3000$path" || echo 000)"
        printf '  %-8s %s\n' "$path" "$code"
        [[ "$code" == 200 ]] || ok=1
    done
    return "$ok"
}

rollback() {
    [[ -x "$prev" ]] || { echo "error: no previous binary at $prev" >&2; exit 1; }
    put "$prev" "$live"
    echo "restored the previous binary"
    restart_and_check || { echo "error: the previous binary did not come up cleanly either; see journalctl -u $service" >&2; exit 1; }
}

case "$mode" in
"")
    step "install the staged build"
    [[ -x staged/portfolio-site ]] || { echo "error: nothing staged; run ./build.sh on the desktop, or ./deploy.sh --build" >&2; exit 1; }
    cat staged/BUILD 2>/dev/null || true
    install staged/portfolio-site
    ;;
--build)
    step "build here"
    git pull --ff-only
    cargo build --release
    install target/release/portfolio-site
    step "warm"
    "$live" warm
    ;;
--rollback)
    step "roll back"
    rollback
    exit 0
    ;;
esac

if restart_and_check; then
    printf '\ndeployed\n'
else
    printf '\nthe new build failed its check; rolling back\n' >&2
    rollback
    exit 1
fi
