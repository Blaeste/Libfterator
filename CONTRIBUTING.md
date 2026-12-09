# Contributing to Libfterator

Libfterator is a tester for the libft project of 42. Bug reports, ideas and pull requests are welcome, in
English or in French. By taking part, you agree to follow the [code of conduct](CODE_OF_CONDUCT.md).

## Before you start

- Open an issue first for anything big: a new check, a change in what passes or fails, a new option. A small
  fix can go straight to a pull request.
- A security problem goes through [SECURITY.md](SECURITY.md), never a public issue.
- For a wrong verdict, give the command you ran, what Libfterator said and what you expected.

## Set up

```sh
git clone -b v2 https://github.com/Blaeste/Libfterator.git libfterator
cd libfterator
./libfterator --help
```

Nothing to install: Python 3.10 or newer, `cc` (clang or gcc), `make`, `ar` and `nm`. It runs on Linux and
WSL: catching `malloc` relies on `ld --wrap`, which macOS lacks. norminette, valgrind and gdb are optional.

There is no `vendor/`: the driver (`driver/`) is standard library only, and must stay that way. The engine
(`engine/`) and the tests of the libft (`tests/`) are in C; the README says how to add a test.

## Check before a pull request

From the root of the repository:

```sh
python3 -m unittest discover -s checks
python3 -m unittest discover -s checks -p test_cli.py    # one module
```

Run them with Python 3.10 (the version of the campus machines) and with a recent 3.x. There is no CI: the
tests are run by hand, so say in the pull request what you ran.

## Rules of the repository

- Never commit a working libft. The checks use a fake libft whose functions do nothing (`checks/fixture.py`)
  and small fake C files (`checks/fakes/`). A complete reference libft stays on your machine, in `selftest/`,
  which git ignores.
- Never commit the subject PDF.
- `--json` and `--stream` are read by [42pal](https://github.com/Blaeste/42pal) (`"format": 1`), and
  Pushterator, Linerator and Printerator follow the same contract. A change there needs a matching change in
  42pal, and `format` goes up if a field changes meaning.
- Every message is written in both languages, where it is used: `tr("Fichiers", "Files")` in Python
  (`driver/lang.py`), `TR()` in C (`engine/lft_test.h`). French is the default.
- Small, focused commits in [Conventional Commits](https://www.conventionalcommits.org/), with a full
  sentence that says the behavior, like `fix(report): out/ keeps the logs of the last 10 runs, never more`.
