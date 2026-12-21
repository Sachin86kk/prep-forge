"""Compile and run only the repository's trusted authored Java examples locally (JDK 13+).
Never use this script to execute website submissions or untrusted code."""
import json, pathlib, subprocess, tempfile, shutil, sys
root=pathlib.Path(__file__).resolve().parent
examples=[]
for path in ("lld-solutions-a.js","lld-solutions-b.js"):
    raw=(root/path).read_text(encoding="utf-8")
    examples.extend(json.loads(raw.split("=",1)[1].strip().removesuffix(";")))
assert sorted(x["id"] for x in examples)==list(range(29,47))
if not shutil.which("javac") or not shutil.which("java"):
    sys.exit("JDK 13 or newer required")
failures=[]
for x in examples:
    try:
        with tempfile.TemporaryDirectory(prefix="prepforge-lld-") as d:
            path=pathlib.Path(d)/"Main.java"
            path.write_text(x["code"],encoding="utf-8")
            subprocess.run(["javac","--release","13","Main.java"],cwd=d,check=True,timeout=30,capture_output=True,text=True)
            out=subprocess.run(["java","-ea","Main"],cwd=d,check=True,timeout=10,capture_output=True,text=True).stdout.strip()
            if out!=x["output"].strip():
                raise ValueError(f"Expected {x['output']!r}, got {out!r}")
            print(f"PASS {x['id']}",flush=True)
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired,ValueError) as exc:
        failures.append(x["id"])
        print(f"FAIL {x['id']}: {exc}",getattr(exc,"stderr",""),flush=True)
if failures:
    sys.exit(f"Failed: {failures}")
print(f"Verified {len(examples)} Java demos")
