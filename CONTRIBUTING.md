# Contributing to Libfterator

Thanks for your help. Libfterator, a tester for the libft project of 42, is a personal project: fixes and
ideas are welcome as issues or pull requests, and the maintainer decides what goes in. Issues and pull requests
may be written in English or French.

## Before you start

- For anything bigger than a small fix (a new check, a change in what passes or fails, a new option), open an
  issue first, so we agree on it before you write code.
- A wrong verdict: open an issue with the command you ran, what Libfterator said, what you expected and what
  `./libfterator --version` prints.
- A security problem: never in a public issue. See [SECURITY.md](SECURITY.md).

## Set up

```sh
git clone -b v2 https://github.com/Blaeste/Libfterator.git libfterator
cd libfterator
./libfterator --help
```

- You need Python 3 (tested with 3.10 and 3.13), `cc` (clang or gcc), `make`, `ar` and `nm`. It runs on Linux
  and WSL: catching `malloc` relies on `ld --wrap`, which macOS lacks. norminette, valgrind and gdb are
  optional.
- Nothing to install: the driver (`driver/`) uses the standard library only, and nothing is bundled. The engine
  (`engine/`) and the tests of the libft (`tests/`) are in C: [Add a test](README.md#add-a-test) says how to
  write one.

## Check your change

Run the tests from the root of the repository, on Python 3.10 and on a recent Python 3:

```sh
python3 -m unittest discover -s checks
```

To run one module only:

```sh
python3 -m unittest discover -s checks -p test_cli.py
```

There is no CI in this repository: the tests are run by hand, so say in the pull request what you ran.

## Rules of the code base

- **Two languages.** Every message is written in French and in English where it is used:
  `tr("Fichiers", "Files")` in Python (`driver/lang.py`), `TR()` in C (`engine/lft_test.h`). French is the
  default, `--lang en` gives English.
- **No working libft.** Never commit one: the checks use a fake libft whose functions do nothing
  (`checks/fixture.py`) and small fake C files (`checks/fakes/`). A complete reference libft stays on your
  machine, in `selftest/`, which git ignores.
- **No subject PDF.** Never commit the subject of 42.
- **42pal reads the output.** `--json` and `--stream` are read by [42pal](https://github.com/Blaeste/42pal)
  (`"format": 1`), and Pushterator, Linerator and Printerator follow the same contract: a change there needs a
  matching change in 42pal, and `format` goes up if a field changes meaning.
- **Small, focused commits** in the [Conventional Commits](https://www.conventionalcommits.org/) format
  (`feat`, `fix`, `docs`, `test`...), in English, whose subject is a full sentence that says the behavior. For
  example: `fix(report): out/ keeps the logs of the last 10 runs, never more`.
- **One topic per pull request.**

## Code of conduct and license

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).

By sending a pull request, you agree that your contribution is released under the MIT license of this
repository, in [LICENSE](LICENSE).
