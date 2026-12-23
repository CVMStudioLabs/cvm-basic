"""Run the local stages with an external SDK and call across languages twice."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sdk = Path(sys.argv[1]).resolve() / "bin"
example = Path(__file__).parent / "examples/basic"
with tempfile.TemporaryDirectory(prefix="compiler test ") as tmp:
    output = Path(tmp) / "mixed.cvm"
    local = {Path(p).name: Path(p) for p in sys.argv[3:]}
    for name in ("cvmpp", "cvmscan", "cvmparse", "cvmgen", "cvmbasic", "cvmld"):
        shutil.copy2(local.get(name, sdk / name), tmp)
    source = example / "main.bas"
    libraries = ["-lguest"]
    expected = b"42"
    if sys.argv[2] == "1":
        # Installed guest libraries use CVM2. Keep the return-value check.
        legacy = Path(tmp) / "legacy.bas"
        legacy.write_text(source.read_text().replace("    PRINT value", ""))
        source, libraries, expected = legacy, [], b""
    subprocess.run([sdk / "cvmcc", "-mcvm" + sys.argv[2], "-O1", "-g",
                    source, example / "shift.c", *libraries, "-o", output],
                   env=dict(os.environ, CVM_BINDIR=tmp), check=True, timeout=30)
    assert subprocess.check_output([sdk / "cvm", output], timeout=10).strip() == expected
    if sys.argv[2] == "2":
        for name, options, lines in [
            ("input", [], b"Minutes? 120 seconds\n"),
            ("files", [], b"Cannot read project.json. Check host file access.\n"),
            ("thermometer", ["--target", "sim-pico2", "--tmp102", "23"], b"Temperature: 23.0000 C\n"),
            ("tables", [], b"Sum of squares = 55\n"),
            ("blink", ["--target", "sim-pico2"], b"LED on\nLED off\n" * 2),
        ]:
            subprocess.run([sdk / "cvmcc", "-g", example / (name + ".bas"),
                            "-lperipherals", "-lfixed", "-lguest", "-o", output], check=True, timeout=30,
                           env=dict(os.environ, CVM_BINDIR=tmp))
            assert subprocess.check_output([sdk / "cvm", *options, output], input=b"2\n", timeout=10) == lines
        invalid = Path(tmp) / "invalid.bas"
        invalid.write_text("DIM temperature\nPRINT temprature\nPRINT missing\n")
        errors = subprocess.run([local["cvmbasic"], invalid], capture_output=True, timeout=10)
        assert errors.returncode and b"Did you mean 'temperature'" in errors.stderr
        assert b"invalid.bas:3:" in errors.stderr
        invalid.write_text("PRINT twice(1,2)\n")
        helper = Path(tmp) / "helper.bas"
        helper.write_text("FUNCTION twice(n)\nRETURN n*2\nEND FUNCTION\n")
        errors = subprocess.run([sdk / "cvmcc", invalid, helper, "-lguest", "-o", output],
                                env=dict(os.environ, CVM_BINDIR=tmp), capture_output=True, timeout=10)
        assert errors.returncode and b"expects 1 argument" in errors.stderr, errors
