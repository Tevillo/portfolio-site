#!/bin/sh
# Renamed. Publishing the database and warming is now ./build.sh --db-only;
# plain ./build.sh also builds and stages the code for ./deploy.sh.
echo "update_db.sh is now ./build.sh --db-only (see README, Deploying)" >&2
exec "$(dirname "$0")/build.sh" --db-only "$@"
