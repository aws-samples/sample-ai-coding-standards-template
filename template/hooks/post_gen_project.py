#!/usr/bin/env python
"""
Post-generation script for cruft template.
"""

import shutil
import subprocess
from pathlib import Path

# Get project directory
PROJECT_DIR = Path.cwd()

# Setup logging
log_file = PROJECT_DIR / "hook.log"


def log(msg):
    with open(log_file, "a") as f:
        f.write(f"{msg}\n")
    print(msg)


log(f"Hook started in {PROJECT_DIR}")

# Create dist directories (before git to avoid issues)
(PROJECT_DIR / "dist" / "functions").mkdir(parents=True, exist_ok=True)
(PROJECT_DIR / "dist" / "layers").mkdir(parents=True, exist_ok=True)
(PROJECT_DIR / "dist" / "shared").mkdir(parents=True, exist_ok=True)


# Initialize git repository
git_cmd = shutil.which("git")
if git_cmd:
    subprocess.run([git_cmd, "init"], check=True)
    # Configure git identity for CI environments
    subprocess.run(
        [git_cmd, "config", "user.email", "template@example.com"],
        check=True,
    )
    subprocess.run(
        [git_cmd, "config", "user.name", "Template Generator"],
        check=True,
    )
    subprocess.run([git_cmd, "add", "."], check=True)
    subprocess.run(
        [git_cmd, "commit", "-m", "Initial commit from cruft template"],
        check=True,
    )

# Create placeholder frontend/dist AFTER git commit (it's in .gitignore)
frontend_dist = PROJECT_DIR / "frontend" / "dist"
frontend_dist.mkdir(parents=True, exist_ok=True)
(frontend_dist / "index.html").write_text(
    "<!DOCTYPE html><html><body>Placeholder - run 'task frontend:build'</body></html>"
)

print("Project initialization complete!")
print("Next steps:")
print("Read README.md")
