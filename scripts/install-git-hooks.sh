#!/bin/sh
# Install the versioned hooks from .githooks/ into .git/hooks/ as symlinks.
# Needed after every fresh clone: .git/hooks/ itself is not versioned.
# Refuses to overwrite an existing non-symlink hook.
set -eu
root=$(git rev-parse --show-toplevel)
hooks_dir=$(git rev-parse --git-path hooks)
case $hooks_dir in /*) ;; *) hooks_dir="$root/$hooks_dir" ;; esac

for src in "$root"/.githooks/*; do
    name=$(basename "$src")
    dst="$hooks_dir/$name"
    if [ -e "$dst" ] && [ ! -L "$dst" ]; then
        echo "skip $name: $dst exists and is not a symlink (move it aside first)" >&2
        continue
    fi
    # Relative link when hooks live in the standard .git/hooks, so the
    # vault can be moved without breaking it.
    if [ "$hooks_dir" = "$root/.git/hooks" ]; then
        ln -sf "../../.githooks/$name" "$dst"
    else
        ln -sf "$src" "$dst"
    fi
    echo "installed $name -> $src"
done
