"""Run the same policy tests against disposable mutants. Exit nonzero on test failure."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

MUTATIONS = {
    "bypass": ("policy.py", "and not self.gate.permits(", "and False and not self.gate.permits(",
               "test_pre_dispatch"),
    "no_keys": ("agents.py", 'args["key"] = keys.setdefault((name, args["user"]), args["key"])',
                "pass", "test_idempotency"),
    "no_verify": ("agents.py", 'if enhanced and name == op and (result.get("error")',
                  'if False and enhanced and name == op and (result.get("error")',
                  "test_post_write_verification"),
}


def exercise(kind):
    file, before, after, test = MUTATIONS[kind]
    original = Path(file).read_text()
    assert original.count(before) == 1
    with TemporaryDirectory() as tmp:
        (Path(tmp)/file).write_text(original.replace(before, after))
        # The repository remains the working directory for data. Only the selected
        # module is shadowed on the test interpreter's import path.
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([tmp, str(Path.cwd()), str(Path("tests").resolve())]))
        return subprocess.run([sys.executable, "-P", "-m", "unittest", "-v",
                               "test_policy.PolicyTests." + test], env=env).returncode


if __name__ == "__main__":
    sys.exit(exercise(sys.argv[1]))
