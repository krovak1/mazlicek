#!/usr/bin/env bash
# Otevře hru v prohlížeči, ať ji můžeš vyzkoušet i bez telefonu.
xdg-open "$(cd "$(dirname "$0")" && pwd)/app/src/main/assets/index.html"
