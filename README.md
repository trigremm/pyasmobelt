# pyasmobelt

Personal CLI toolbox (collect files, add path comments, and more).

## Install

```bash
pip install -e .
```

## Usage

```bash
asmobelt <command> [options]
```

### Commands

#### concat-py-files

Concatenate file contents from a directory into a single output file.

Options:
- `-p, --path` (required): directory to scan
- `-o, --output`: output file (default: `prompt.txt`)
- `-i, --ignore`: extra ignore patterns (space-separated)
- `-e, --include`: comma-separated extensions/filenames to include
- `-x, --exclude`: comma-separated extensions/filenames to exclude

Example:

```bash
asmobelt concat-py-files -p backend/app -o prompt_backend_app.txt
```

#### add-path-comment

Insert a file-path comment at the top of supported source files.

Options:
- `-f, --files`: specific files to process
- `--stdin`: read additional file paths from stdin
- `-d, --directory`: process all supported files in a directory recursively
- `--root`: root dir for relative paths (defaults to `--directory` or cwd)
- `--ignore-dirs`: directory names to ignore when using `--directory`
- `--max-remove`: max existing header lines to remove (default: 3)
- `--no-trim-leading-blank-lines`: keep blank lines after removing old header
- `--dry-run`: report changes without writing
- `-v, --verbose`: verbose output

Examples:

```bash
# Process a directory (root defaults to directory)
asmobelt add-path-comment -d backend/app

# Process specific files
asmobelt add-path-comment -f file1.py file2.js

# Use with git (modified files)
git ls-files --modified | asmobelt add-path-comment --stdin --root backend/app
```

#### uuid

Generate UUIDs with randomized uppercase letters.

Options:
- `-n, --count`: number of UUIDs to generate (default: 20)
- `--upper-ratio`: probability that each hex letter is uppercased, 0 to 1 (default: 0.3)
- `--not-block-case`: randomize case per letter instead of per dash-separated block (default: per block)

Example:

```bash
asmobelt uuid -n 20 --upper-ratio 0.6 --not-block-case
```

#### format

Format Python code using ruff.

```bash
asmobelt format            # current directory
asmobelt format src --check  # report only, exit 1 if anything would change
```

#### git-pull-all (alias: `GPA`)

Find every `.git` repo under a directory and pull it, a few in parallel.

Options:
- `-d, --dir`: root directory to scan (default: current dir)
- `--no-ff-only`: allow non-fast-forward pulls (default pulls with `--ff-only`)
- `-j, --jobs`: repos pulled in parallel (default: 5)
- `--sequential`: pull repos one at a time, overrides `--jobs`
- `--timeout`: per-repo timeout in seconds (default: 120)
- `--exclude`: extra directory name to skip (repeatable)

Each repo prints as soon as it finishes, so a slow one never hides the rest. Git runs
non-interactively (no credential/passphrase prompt can block it) with ssh
`ConnectTimeout`/keepalives, so an unreachable remote fails in seconds rather than
sitting on a dead connection. A repo that blows the timeout is killed along with its
ssh child, and Ctrl-C stops the run cleanly, listing the repos it never got to.

If a large run dies partway through with `Connection timed out` on every remaining repo,
lowering `--jobs` or reaching for `--sequential` will probably not help: some firewalls cut
the host off once it opens enough SSH sessions in a short window, and that threshold counts
total sessions, not concurrent ones. Reuse one connection instead, by adding to each GitHub
`Host` block in `~/.ssh/config`:

```
    ControlMaster auto
    ControlPath ~/.ssh/cm-%n
    ControlPersist 300s
```

Use `%n`, not `%C`, when two `Host` aliases differ only by `IdentityFile`: `%C` hashes just
host/port/user, so the aliases collide on one socket and the second one silently
authenticates with the first one's key.

```bash
asmobelt GPA -d /workspace -j 4 --timeout 60
asmobelt GPA -d /workspace --sequential
```

#### chown

Run `sudo chown -R asmo:asmo` on a directory (default: `backend`).

```bash
asmobelt chown            # backend/
asmobelt chown ./data
```

#### git-branch-all (alias: `GBA`)

Find every `.git` repo under a directory and print its current branch.

Options:
- `-d, --dir`: root directory to scan (default: current dir)
- `--exclude`: extra directory name to skip (repeatable)

#### git-branch-off (alias: `GBO`)

Same scan as `git-branch-all`, but print only the repos that are **not** on master/main/dev/prod, with their actual branch. Detached HEADs are listed too.

Options:
- `-d, --dir`: root directory to scan (default: current dir)
- `--exclude`: extra directory name to skip (repeatable)
- `--base`: extra branch to treat as a base one (repeatable; master/main/dev/prod always are)

#### git-cleanup

Delete local branches already merged into master/main/dev in one repo. Dry-run unless `--confirm` is given.

Options:
- `-d, --dir`: repository directory (default: current dir)
- `--protected`: extra protected branch (repeatable; master/main/dev are always protected)
- `--confirm`: actually delete (default is a dry-run)
- `-f, --force`: use `git branch -D` instead of `-d`

#### git-cleanup-all (alias: `GCA`)

Same as `git-cleanup`, for every `.git` repo under a directory. Takes the `git-cleanup` options plus `--exclude` (extra directory name to skip, repeatable).

```bash
asmobelt GCA -d /workspace            # dry-run across the workspace
asmobelt GCA -d /workspace --confirm
```

#### version

```bash
asmobelt version          # also: asmobelt --version / -v
```

#### Docker commands

```bash
asmobelt docker-builder-prune    # Prune builder cache (>36h)
asmobelt docker-container-prune  # Prune stopped containers
asmobelt docker-image-prune      # Prune dangling images
asmobelt docker-size             # Show docker images sizes
asmobelt docker-stop-all         # Stop all running containers
asmobelt docker-system-prune     # Prune system (containers, networks, images, cache)
```

`docker-container-prune`, `docker-stop-all` and `docker-system-prune` refuse to run without `--confirm`.

## Development

```bash
make install   # pip install -e .
make format    # ruff check --fix + ruff format (or: make f)
```

### Makefiles

Modular makefiles in `makefiles/` included from root `Makefile`:
- `format.mk` - Ruff-based formatting and linting
- `asmobelt.mk` - Asmobelt CLI command targets
- `install.mk` - Pip install
- `git.mk` - Git operations (available for inclusion)
