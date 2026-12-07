"""Verify the version-specific archive using the public Zenodo versions endpoint."""
import json
import urllib.request
from datetime import datetime, timezone
from common import HERE, save


def verify():
    f=HERE/"release.json"
    release=json.loads(f.read_text(encoding="utf8"))
    assert release["tagName"]=="v0.2.1" and not release["isDraft"]
    endpoint="https://zenodo.org/api/records/24440623/versions?size=25"
    checked=datetime.now(timezone.utc).isoformat()
    try:
        request=urllib.request.Request(endpoint,headers={"User-Agent":"Sim2Web-release-verification"})
        with urllib.request.urlopen(request,timeout=20) as res:
            records=json.load(res)["hits"]["hits"]
        rows=[dict(id=r["id"],doi=r.get("doi"),version=r["metadata"].get("version"),
                   related=r["metadata"].get("related_identifiers",[]),url=r["links"].get("self_html"))
              for r in records]
        save(HERE/"zenodo_versions.json",dict(checked_utc=checked,endpoint=endpoint,records=rows))
        tag="https://github.com/kuonijiwa/Sim2Web/tree/v0.2.1"
        hit=next((r for r in rows if r["version"] in ("v0.2.1","0.2.1") and
                  any(x.get("identifier","").lower()==tag.lower() for x in r["related"]) and r["doi"]),None)
        if hit:
            release.update(doi=hit["doi"],zenodo_url=hit["url"],zenodo_status="confirmed")
        else:
            release["zenodo_status"]="已查询版本记录，尚无与本次标签匹配的公开 DOI。"
    except (OSError,ValueError,KeyError) as exc:
        release["zenodo_status"]="当前查询失败："+str(exc)
    release["zenodo_checked_utc"]=checked
    save(f,release)
    print(release.get("doi") or release["zenodo_status"])
if __name__=="__main__":
    verify()
