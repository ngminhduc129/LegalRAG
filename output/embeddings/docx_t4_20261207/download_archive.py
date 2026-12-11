from pathlib import Path
import getpass, shutil, sys, urllib.request
from urllib.parse import urlparse
target = Path(sys.argv[1]).resolve()
if target.exists():
    raise FileExistsError(target)
url = getpass.getpass("Waiting for the Drive download reference: ")
host = urlparse(url)
assert host.scheme == "https" and host.hostname.endswith(".oaiusercontent.com")
part = target.with_suffix(".zip.part")
with urllib.request.urlopen(url, timeout=120) as stream, part.open("xb") as out:
    shutil.copyfileobj(stream, out, 1024*1024)
part.rename(target)
print("Downloaded", target.name, target.stat().st_size)
