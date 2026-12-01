"""Download the LEAF Shakespeare partition (as packaged by TensorFlow Federated) into data/shakespeare/.

    python scripts/get_shakespeare.py

Needs network access and the optional h5py package (pip install h5py) to load it afterwards.
data/ is gitignored, so the files are never committed.
"""
import os
import tarfile
import urllib.request

URL = "https://storage.googleapis.com/tff-datasets-public/shakespeare.tar.bz2"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "shakespeare")

os.makedirs(OUT, exist_ok=True)
archive = os.path.join(OUT, "shakespeare.tar.bz2")
if not os.path.exists(archive):
    print("downloading", URL)
    urllib.request.urlretrieve(URL, archive)
with tarfile.open(archive, "r:bz2") as tf:
    names = tf.getnames()
    if any(os.path.isabs(n) or ".." in n.split("/") for n in names):
        raise RuntimeError("unexpected paths in archive")
    kw = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
    tf.extractall(OUT, **kw)
print("extracted", ", ".join(names), "to", os.path.normpath(OUT))
