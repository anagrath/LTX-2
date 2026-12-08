"""Use the Ripper handoff with a service-local NVML matching its loaded driver."""
import runpy
import sys
import subprocess
import time
from pathlib import Path

runner = Path.home() / "Code/elschema/helpers/ripper-rtx.py"
main = runpy.run_path(str(runner))["main"]
remote = main.__globals__["remote"]

def with_matching_nvml(argv, **kwargs):
    if argv[:2] == ["systemd-run", "--user"]:
        argv = [*argv[:2],
                "--setenv=LD_LIBRARY_PATH=/home/anagrath/.cache/ripper-nvml-595.99.02",
                *argv[2:]]
        for attempt in range(4):
            result=remote(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,**kwargs)
            print(result.stdout,end='',flush=True)
            if result.returncode==0 or 'Ripper RTX is reserved; wait for the running job' not in result.stdout:
                return result
            if attempt<3: time.sleep(8)
        return result
    return remote(argv, **kwargs)

main.__globals__["remote"] = with_matching_nvml
sys.argv[1:1] = ["run", "--mode", "video", "--max-seconds", "1500"]
sys.exit(main())
