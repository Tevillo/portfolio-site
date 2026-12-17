#!/usr/bin/env bash
# Desktop side of a deploy: do the heavy work here so the server only restarts.
#
# Usage: ./build.sh             build, test, stage the binary, publish the database, warm
#        ./build.sh --db-only   publish the database and warm (after tagging in digiKam)
#        ./build.sh --force     publish even if the database looks gutted
#
# This checkout is on the server's drive, so staged/ is already on the server.
# Then run ./deploy.sh there to put the staged binary live.

set -euo pipefail

db_only=0 force=0
for arg in "$@"; do
    case "$arg" in
    --db-only) db_only=1 ;;
    --force) force=1 ;;
    *) sed -n '4,6p' "$0" | sed 's/^# //' >&2; exit 2 ;;
    esac
done

cd "$(dirname "$(realpath "$0")")"
export PATH="$HOME/.cargo/bin:$PATH"
source_db="$HOME/Pictures/digikam4.db"
live_db="../photos/digikam4.db"

[[ -f "$source_db" ]] || { echo "error: no digiKam database at $source_db (on the server, use ./deploy.sh --build)" >&2; exit 1; }
[[ -d ../photos ]] || { echo "error: ../photos is missing (is the server's drive mounted?)" >&2; exit 1; }

step() { printf '\n== %s\n' "$*"; }

if ((!db_only)); then
    step "build"
    # Compiled on the desktop's own disk (the mount is slow), for baseline
    # x86-64 so it runs on the server's older CPU.
    export CARGO_TARGET_DIR="$HOME/.cache/portfolio-site/target"
    export RUSTFLAGS="-C target-cpu=x86-64" CFLAGS="-O2 -march=x86-64 -mtune=generic"
    # Compile aws-lc (TLS for outgoing requests) into the binary rather than
    # linking the desktop's system copy, which the server does not have.
    export AWS_LC_SYS_USE_SYSTEM=0
    cargo build --release
    built="$CARGO_TARGET_DIR/release/portfolio-site"

    # The server has only the base system libraries; anything else won't load.
    extra="$(ldd "$built" | awk '{print $1}' | grep -vE '^(linux-vdso|libc|libm|libgcc_s|ld-linux-x86-64|/lib64/ld-linux-x86-64)\.so' || true)"
    if [[ -n "$extra" ]]; then
        echo "error: the binary links libraries the server may not have:" >&2
        echo "$extra" >&2
        exit 1
    fi

    if cmp -s "$built" staged/portfolio-site; then
        echo "binary unchanged; not retesting"
    else
        step "test"
        cargo test --release
        mkdir -p staged
        cp "$built" staged/portfolio-site.tmp && mv -f staged/portfolio-site.tmp staged/portfolio-site
        commit="$(git rev-parse --short HEAD)"
        git diff --quiet HEAD -- src Cargo.toml Cargo.lock || commit+=" + uncommitted changes"
        printf 'commit: %s\nbuilt:  %s\n' "$commit" "$(date '+%F %T %Z')" | tee staged/BUILD
        echo "staged"
    fi
fi

step "publish the database"
# A consistent snapshot (safe while digiKam is open), checked, then renamed
# over the served copy. Refused if it lost over half its images or tags, as an
# aborted digiKam migration once did.
incoming="$live_db.incoming"
trap 'rm -f "$incoming"' EXIT
rm -f "$incoming"
sqlite3 -readonly "$source_db" ".backup '$incoming'"
check="$(sqlite3 -readonly "$incoming" 'PRAGMA quick_check;')"
[[ "$check" == ok ]] || { echo "error: snapshot failed its integrity check: $check" >&2; exit 1; }

counts() { sqlite3 -readonly "$1" 'SELECT (SELECT count(*) FROM Images), (SELECT count(*) FROM Tags);' 2>/dev/null | tr '|' ' ' || echo "0 0"; }
read -r new_images new_tags < <(counts "$incoming")
read -r old_images old_tags < <([[ -f "$live_db" ]] && counts "$live_db" || echo "0 0")
echo "images $old_images -> $new_images, tags $old_tags -> $new_tags"
if ((!force && (new_images * 2 < old_images || new_tags * 2 < old_tags))); then
    echo "error: less than half the images or tags of the served database; not publishing (--force to override)" >&2
    exit 1
fi
mv -f "$incoming" "$live_db"
echo "published"

step "warm renditions and faces"
# With the binary deploy.sh will run: the staged one, else the live one.
bin=staged/portfolio-site
[[ -x "$bin" ]] || bin=./portfolio-site
"$bin" warm

if ((!db_only)) && ! cmp -s staged/portfolio-site portfolio-site; then
    printf '\nA new binary is staged. Run ./deploy.sh on the server.\n'
fi
