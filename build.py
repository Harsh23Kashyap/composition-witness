"""Build static assets with a checked payload and content-addressed script."""
import hashlib
import json
from pathlib import Path
import shutil

root = Path(__file__).resolve().parent
website = root/"website"
website.mkdir(exist_ok=True)
obj = {"inputs": json.loads((root/"inputs/cohort.json").read_text()),
       "results": json.loads((root/"results/study.json").read_text()),
       "validation": json.loads((root/"results/independent-check.json").read_text()),
       "controls": json.loads((root/"results/controls.json").read_text())}
payload = (json.dumps(obj, separators=(",", ":"))+"\n").encode()
(website/"study.json").write_bytes(payload)
digest = hashlib.sha256(payload).hexdigest()
js = (root/"src/app.js").read_text().replace("__PAYLOAD_SHA__",digest)
name = "app."+hashlib.sha256(js.encode()).hexdigest()[:16]+".js"
for file in website.glob("app.*.js"):
    file.unlink()
(website/name).write_text(js)
(website/"index.html").write_text((root/"src/index.html").read_text().replace("__APP__",name))
shutil.copy2(root/"src/style.css",website/"style.css")
shutil.copy2(root/"NOTICE.md",website/"NOTICE.md")
(website/"404.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Composition Witness</title><h1>This combination has no page.</h1><p><a href="/composition-witness/">Return to Composition Witness</a></p></html>\n')
print(json.dumps({"script":name,"payload_bytes":len(payload),"payload_sha256":digest},indent=2))
