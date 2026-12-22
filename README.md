# lossdb

Find known bugs in your Python packages that silently lose or change your data.

**[See it happen, or check your project in the browser](https://prasadrandika.github.io/lossdb/)**

Security scanners look for CVEs. They do not tell you that the version of a library you use deletes a database column or moves settings to the wrong place in a config file, without any error. lossdb does.

```
$ lossdb check
uv.lock: 41 packages checked

LOSS-0002  sqlite-utils 4.2.1  (uv.lock)
  upsert_all() overwrites values with NULL when records have different keys
  When: You pass upsert_all() records that do not all have the same keys.
  Do:   Upgrade. Fixed in 4.2.2.
  See:  https://github.com/simonw/sqlite-utils/issues/873

1 known data bug found.
```

## Install

```
pip install git+https://github.com/prasadrandika/lossdb
```

It needs Python 3.11 or newer and has no dependencies.

## Use

```
lossdb check                    # requirements and lock files in this folder
lossdb check path/to/uv.lock    # one file
lossdb check --installed        # packages in this environment
lossdb check --json             # for scripts
lossdb list tomlkit             # every known bug in one package
```

It reads `requirements*.txt`, `uv.lock`, `poetry.lock`, `pdm.lock`, `pylock.toml` and `Pipfile.lock`. It works offline and sends nothing anywhere. The exit code is 1 when it finds a bug, 0 when it finds none and 2 when it cannot check.

A result means that your version has the bug. You are affected only if your code does what the "When" line says.

## Every bug is tested

Each bug has a small script in `repros/`. `verify.py` runs that script against every stable release of the package on PyPI, and the affected versions come from those runs, not from a changelog. If the script crashes on an old release, that release is left out instead of being marked as affected.

```
python verify.py LOSS-0002      # run one bug against every release
python demos.py                 # save the output that the page shows
python build.py                 # rebuild the list and the page
```

`verify.py` needs `uv` and `packaging`. It installs and runs old releases of the packages, so use a virtual machine or a container.

## What is missing

The list has 39 bugs in 14 packages, so "No known data bugs found" does not mean that your packages have none. New releases are not included until they are tested.

To add a bug, send its script and the entry in `build.py`.

## Note

I built this with Claude. One of the bugs, LOSS-0001, is one that I reported and sent a fix for.

MIT license.
