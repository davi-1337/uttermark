"""Build two independent static rankings with a row-level example browser."""
from pathlib import Path
import json, hashlib, shutil, re
site=Path(__file__).resolve().parent
repo=site.parent
out=site/"public"
out.mkdir(exist_ok=True)
for item in ("index.html","style.css","ui.js","mark.svg","_headers"):
    shutil.copyfile(site/item,out/item)
for track,name in [("","bench"),("-de","de")]:
    result=json.loads((repo/f"results{track}.json").read_text())
    src=(repo/"data"/f"{name}.jsonl").read_bytes()
    assert hashlib.sha256(src).hexdigest()==result["sha256"]
    cases=[json.loads(line) for line in src.splitlines()]
    result["examples"]=[{k:x[k] for k in ("id","verbatim","alternatives","language","review_required")} for x in cases]
    assert len(cases)==result["n"]
    for row in result["systems"]:
        assert re.fullmatch("[a-z0-9-]+",row["id"])
        path=repo/("predictions"+track)/(row["id"]+".json")
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row["sha256"], row["id"]
        pred=json.loads(path.read_bytes())
        assert set(pred)=={x["id"] for x in cases}
        row["outputs"]=[[pred[x["id"]]["text"],pred[x["id"]]["review"]] for x in cases]
    (out/f"{name}.json").write_text(json.dumps(result,separators=(",",":"),ensure_ascii=False))
    print(name,result["n"],len(result["systems"]))
assert {x.name for x in out.iterdir()}=={"index.html","ui.js","style.css","mark.svg","_headers","bench.json","de.json"}
