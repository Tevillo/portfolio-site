#!/usr/bin/env bash
# Publish the digiKam database to the site, then build what it now needs.
#
# Usage: ./update_db.sh [--force]
#
# Run on the desktop, where digiKam and its database live; the server's drive
# is mounted at /mnt/server. Run it after tagging anything the site reads
# (portfolio/*, People, faces, ratings, a job's thumbnail, the Archive tree) or
# after adding photos.
#
# 1. Snapshot. `sqlite3 .backup` rather than `cp`: digiKam may be writing to
#    the database while it is open, and a plain copy can catch it mid-write.
#    The backup API takes a consistent snapshot even then.
# 2. Check. The snapshot must pass an integrity check and must not have lost
#    most of its images or tags against the copy the site is serving now. A
#    half-built database (an aborted digiKam migration did exactly this on
#    2026-12-17) would otherwise empty the portfolio and /people the moment it
#    lands. --force skips the size comparison, for a deliberate big cleanup.
# 3. Swap. Written beside the live copy, then renamed over it, so the site never
#    reads a half-copied file. Its caches reload on the next request.
# 4. Warm. Builds the renditions and face crops for anything new, using this
#    machine's CPU over the mount, so the old server never builds them on a
#    visitor's request. Uses the deployed binary, so the files match the code
#    the server is running.

set -euo pipefail

force=0
case "${1:-}" in
"") ;;
--force) force=1 ;;
*)
    echo "usage: $0 [--force]" >&2
    exit 2
    ;;
esac

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source_db="$HOME/Pictures/digikam4.db"
live_db="$script_dir/../photos/digikam4.db"
staged_db="$live_db.incoming"

if [[ ! -f "$source_db" ]]; then
    echo "error: no digiKam database at $source_db (run this on the desktop)" >&2
    exit 1
fi
if [[ ! -d "$(dirname "$live_db")" ]]; then
    echo "error: $(dirname "$live_db") is not there (is the server's drive mounted?)" >&2
    exit 1
fi

trap 'rm -f "$staged_db"' EXIT

echo "snapshotting $source_db"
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

# "Lost most of it" is under half of what the site has now.
if ((force == 0)) && { ((new_images * 2 < old_images)) || ((new_tags * 2 < old_tags)); }; then
    echo "error: the new database has less than half the images or tags of the one" >&2
    echo "the site is serving. Not publishing it. If that is intended, rerun with --force." >&2
    exit 1
fi

mv -f "$staged_db" "$live_db"
trap - EXIT
echo "published to $live_db"

bin="$script_dir/portfolio-site"
if [[ -x "$bin" ]]; then
    echo "warming renditions and faces"
    (cd "$script_dir" && "$bin" warm)
else
    echo "warning: no deployed binary at $bin, so nothing was warmed" >&2
fi
