#!/usr/bin/env bash
# Run once inside this folder. Needs git + GitHub CLI (gh auth login) .
set -e
git init -b main
git add .
git commit -m "Initial release: repopulse 0.1.0"
gh repo create repopulse --public --source=. --remote=origin --push \
  --description "Zero-dependency CLI that takes the pulse of any git repo: hotspots, bus factor, commit heatmap" 
gh repo edit --add-topic git --add-topic cli --add-topic developer-tools --add-topic python --add-topic analytics
