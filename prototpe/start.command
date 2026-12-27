#!/bin/zsh
cd -- "${0:A:h}"
/Users/sunny/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m http.server 8765 --bind 127.0.0.1
