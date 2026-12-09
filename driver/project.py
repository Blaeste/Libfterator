"""Copie de travail du projet : le dossier d'origine n'est jamais modifié."""
import os
import re
import shutil
import stat
import subprocess
import tempfile
from collections import namedtuple
from pathlib import Path

from .lang import tr

MakeResult = namedtuple("MakeResult", "code output")

_CLEAN_ENV = ("MAKEFLAGS", "MFLAGS", "MAKELEVEL", "MAKEOVERRIDES", "CC", "CFLAGS",
              "AR", "ARFLAGS", "LDFLAGS", "NAME")
# "[Errno 13] Permission denied: '/chemin'" : la raison seule.
_ERRNO = re.compile(r"^\[Errno \d+\] (?P<reason>.*?)(?:: '.*')?$")


class CopyError(Exception):
    """Le projet n'a pas pu être copié (un fichier illisible).

    files : [(chemin dans le projet, raison)]."""

    def __init__(self, files):
        super().__init__(files)
        self.files = files


def _ignore_factory(tester_root):
    def ignore(directory, names):
        ignored = []
        for name in names:
            path = Path(directory) / name
            if name == ".git" or (tester_root and path.resolve() == tester_root):
                ignored.append(name)
        return ignored
    return ignore


def _reason(text):
    match = _ERRNO.match(text)
    return match.group("reason") if match else text


def _make_writable(top):
    """Rend top et tout ce qu'il contient modifiable et effaçable par nous.

    Jamais à travers un lien, qui mène hors de la copie. Un chemin disparu ou
    refusé est laissé tel quel : rmtree dira ce qui reste."""
    def own(path, bits):
        try:
            mode = os.lstat(path).st_mode
            if not stat.S_ISLNK(mode):
                os.chmod(path, mode | bits)
        except OSError:
            pass
    own(str(top), 0o700)
    # De haut en bas : un dossier est ouvert avant que walk n'y descende.
    for folder, dirs, files in os.walk(str(top)):
        for name in dirs:
            own(os.path.join(folder, name), 0o700)
        for name in files:
            own(os.path.join(folder, name), 0o600)


class Workspace:
    def __init__(self, source, work_root, tester_root=None):
        self.source = Path(source).resolve()
        work_root = Path(work_root)
        work_root.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix="run-", dir=str(work_root)))
        self.lib = self.root / "libft"
        try:
            shutil.copytree(str(self.source), str(self.lib), symlinks=True,
                            ignore=_ignore_factory(tester_root))
        except shutil.Error as err:
            self.cleanup()
            raise CopyError([(self._name(entry[0]), _reason(str(entry[-1])))
                             for entry in err.args[0]]) from None
        except OSError as err:
            self.cleanup()
            raise CopyError([(self._name(err.filename or self.source),
                              err.strerror or str(err))]) from None
        # La copie est à nous : un projet en lecture seule doit s'y construire.
        _make_writable(self.lib)
        # Les restes d'une ancienne compilation fausseraient tous les contrôles.
        for pattern in ("*.o", "*.a"):
            for path in self.lib.rglob(pattern):
                path.unlink()
        self.env = {k: v for k, v in os.environ.items() if k not in _CLEAN_ENV}
        self.env["LC_ALL"] = "C"

    def _name(self, path):
        """Le chemin d'un fichier dans le projet ; le dossier du projet en entier."""
        name = os.path.relpath(str(path), str(self.source))
        return str(self.source) if name == "." else name

    @property
    def archive(self):
        return self.lib / "libft.a"

    def make(self, *args, timeout=180):
        try:
            proc = subprocess.run(["make", "-C", str(self.lib)] + list(args),
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  env=self.env, timeout=timeout)
        except subprocess.TimeoutExpired:
            return MakeResult(124, tr("make %s : plus de %d s",
                                      "make %s: more than %d s") % (" ".join(args), timeout))
        except OSError as err:
            return MakeResult(127, tr("make introuvable : %s", "make not found: %s") % err)
        return MakeResult(proc.returncode, proc.stdout.decode("utf-8", "replace"))

    def objects(self):
        return sorted(self.lib.rglob("*.o"))

    def cleanup(self):
        shutil.rmtree(str(self.root), ignore_errors=True)
        if self.root.exists():
            # Un dossier sans droit d'écriture (copié avant une erreur, ou fait
            # par make) garde ses fichiers : le rendre modifiable, et recommencer.
            _make_writable(self.root)
            shutil.rmtree(str(self.root), ignore_errors=True)
