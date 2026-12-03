#!/usr/bin/env bash

root="$(dirname "$(readlink -f "$0")")"
cd "$root"

exec nix develop --command python -m cromulant.main "$@"

