#!/usr/bin/env bash
# Do all the heavy work on the desktop, so deploying is only a restart.
#
# Usage: ./build.sh             build + test + stage the binary, publish the
#                               database, warm renditions and faces
#        ./build.sh --db-only   skip the code: publish the database and warm
#                               (after tagging or adding photos)
#        ./build.sh --force     publish even if the database looks gutted
#                               (combines with --db-only)
#
# Run on the desktop, where digiKam and its database live. This checkout is on
# the server's drive (mounted at /mnt/server), so whatever is staged here is
# already on the server: ./deploy.sh, run there, swaps it in and restarts.
#
# 1. Build. Compiled in a target folder on the desktop's own disk (compiling
#    over the mount is slow), for baseline x86-64, so the binary runs on the
#    server's older CPU whatever this machine's defaults become. deploy.sh
#    runs it once on the server before installing it, as the real check.
# 2. Test, only when the binary changed. A database-only run skips this.
# 3. Stage. staged/portfolio-site plus staged/BUILD (commit, time, host). The
#    live ./portfolio-site is untouched until deploy.sh.
# 4. Publish the database. A consistent snapshot (`sqlite3 .backup`, safe while
#    digiKam is open), an integrity check, a refusal if it has lost more than
#    half its images or tags against the served copy (an aborted digiKam
#    migration did exactly that on 2026-12-17), then an atomic rename over the
#    served copy. The site's caches reload on the next request.
# 5. Warm. Renditions and face crops for anything new, built here with the
#    staged binary, so the old server never builds them on a visitor's request.

set -euo pipefail

db_only=0
force=0
for arg in "$@"; do
    case "$arg" in
    --db-only) db_only=1 ;;
    --force) force=1 ;;
    *)
        sed -n '4,10p' "$0" | sed 's/^# \{0,1\}//' >&2
        exit 2
        ;;
    esac
done

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$script_dir"
source_db="$HOME/Pictures/digikam4.db"
live_db="$script_dir/../photos/digikam4.db"
staged_dir="$script_dir/staged"
target_dir="${PORTFOLIO_TARGET_DIR:-$HOME/.cache/portfolio-site/target}"
cargo="${CARGO:-$(command -v cargo || echo "$HOME/.cargo/bin/cargo")}"

if [[ ! -f "$source_db" ]]; then
    echo "error: no digiKam database at $source_db (build.sh runs on the desktop;" >&2
    echo "on the server, use ./deploy.sh --build)" >&2
    exit 1
fi
if [[ ! -d "$(dirname "$live_db")" ]]; then
    echo "error: $(dirname "$live_db") is not there (is the server's drive mounted?)" >&2
    exit 1
fi

step() { printf '\n== %s\n' "$*"; }

# ---------------------------------------------------------------- code
if ((db_only == 0)); then
    step "build"
    # Baseline x86-64 for both the Rust code and the C in the bundled SQLite.
    export RUSTFLAGS="-C target-cpu=x86-64"
    export CFLAGS="-O2 -march=x86-64 -mtune=generic"
    export CARGO_TARGET_DIR="$target_dir"
    "$cargo" build --release
    built="$target_dir/release/portfolio-site"

    if cmp -s "$built" "$staged_dir/portfolio-site" 2>/dev/null; then
        echo "binary unchanged since the last build; not retesting"
    else
        step "test"
        "$cargo" test --release

        step "stage"
        mkdir -p "$staged_dir"
        cp "$built" "$staged_dir/portfolio-site.tmp"
        mv -f "$staged_dir/portfolio-site.tmp" "$staged_dir/portfolio-site"
        commit="$(git rev-parse --short HEAD)"
        # Only what goes into the binary counts; an edited script does not.
        git diff --quiet HEAD -- src Cargo.toml Cargo.lock \
            || commit="$commit + uncommitted code changes"
        {
            echo "commit: $commit"
            echo "built:  $(date '+%Y-%m-%d %H:%M:%S %Z')"
            echo "host:   $(hostname)"
        } > "$staged_dir/BUILD"
        cat "$staged_dir/BUILD"
        echo "staged; run ./deploy.sh on the server to put it live"
    fi
fi

# ---------------------------------------------------------------- database
step "publish the database"
staged_db="$live_db.incoming"
trap 'rm -f "$staged_db"' EXIT
rm -f "$staged_db"
sqlite3 -readonly "$source_db" ".backup '$staged_db'"

check="$(sqlite3 -readonly "$staged_db" "PRAGMA quick_check;")"
if [[ "$check" != "ok" ]]; then
    echo "error: the snapshot failed its integrity check:" >&2
    echo "$check" >&2
    exit 1
fi

counts() {
    sqlite3 -readonly "$1" "SELECT (SELECT count(*) FROM Images) || ' ' || (SELECT count(*) FROM Tags);"
}
read -r new_images new_tags < <(counts "$staged_db")
if [[ -f "$live_db" ]]; then
    read -r old_images old_tags < <(counts "$live_db" 2>/dev/null || echo "0 0")
else
    old_images=0 old_tags=0
fi
echo "images $old_images -> $new_images, tags $old_tags -> $new_tags"
if ((force == 0)) && { ((new_images * 2 < old_images)) || ((new_tags * 2 < old_tags)); }; then
    echo "error: the new database has less than half the images or tags of the one" >&2
    echo "the site is serving. Not publishing it. If that is intended, rerun with --force." >&2
    exit 1
fi
mv -f "$staged_db" "$live_db"
trap - EXIT
echo "published"

# ---------------------------------------------------------------- warm
step "warm renditions and faces"
# The staged binary if there is one, since it is what deploy.sh will run;
# otherwise the live one.
bin="$staged_dir/portfolio-site"
[[ -x "$bin" ]] || bin="$script_dir/portfolio-site"
if [[ -x "$bin" ]]; then
    # The progress lines are dropped; warm's own exit status is what counts.
    set +e
    "$bin" warm 2>&1 | grep -vE '^\s+\[[0-9]+/[0-9]+\] photos processed'
    warm_status=${PIPESTATUS[0]}
    set -e
    if ((warm_status != 0)); then
        echo "error: warm failed (exit $warm_status)" >&2
        exit 1
    fi
else
    echo "warning: no binary to warm with" >&2
fi

if ((db_only == 0)) && ! cmp -s "$staged_dir/portfolio-site" "$script_dir/portfolio-site" 2>/dev/null; then
    printf '\nA new binary is staged. Run ./deploy.sh on the server to put it live.\n'
fi
