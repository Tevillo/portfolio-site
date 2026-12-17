#!/bin/sh
# Renamed. Deploying is now ./build.sh on the desktop (compile, test, publish,
# warm), then ./deploy.sh on the server (install, restart, check). What this
# script used to do, building on the server itself, is ./deploy.sh --build.
echo "reset.sh is now ./deploy.sh --build (see README, Deploying)" >&2
exec "$(dirname "$0")/deploy.sh" --build "$@"
