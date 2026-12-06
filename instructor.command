#!/bin/zsh -l
# Double-click in Finder: opens the instructor menu (ground school / flight).
cd "${0:A:h}/instructor" && exec python3 -I instructor.py "$@"
