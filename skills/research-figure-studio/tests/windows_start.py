"""Start the real Windows wrapper and read its loopback editor without any account."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.request import ProxyHandler, build_opener

def check(wrapper):
    with tempfile.TemporaryFile() as log:
        proc=subprocess.Popen([os.environ["COMSPEC"],"/d","/c",wrapper.name],
                              cwd=wrapper.parent,stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                time.sleep(.2)
                log.seek(0)
                out=log.read()
                match=re.search(rb"http://127\.0\.0\.1:\d+/[a-f0-9]{48}/1",out)
                if match:
                    with build_opener(ProxyHandler({})).open(match[0].decode(),timeout=8) as page:
                        assert b'id="aiProvider"' in page.read()
                    print("Windows wrapper served the editor.")
                    return
                if proc.poll() is not None:break
            raise RuntimeError(out.decode("utf8",errors="replace")[-800:])
        finally:
            if proc.poll() is None:
                subprocess.run(["taskkill.exe","/F","/T","/PID",str(proc.pid)],capture_output=True)
            proc.wait(timeout=5)

if __name__=="__main__":check(Path(sys.argv[1]).resolve())
