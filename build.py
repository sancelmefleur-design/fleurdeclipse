"""Relit les flux RSS (podcasts et YouTube) et écrit data.json pour la page."""
import json, re, html, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

PODCASTS = {
    "eps": "https://anchor.fm/s/50499850/podcast/rss",
    "eps2": "https://anchor.fm/s/113277e8c/podcast/rss",
}
YOUTUBE = "https://www.youtube.com/feeds/videos.xml?channel_id=UCebon56u9TlyAawzvVCnc8A"
N_EPS, N_VIDS = 1000, 15  # tout garder : la recherche porte sur l'ensemble
NS = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd",
      "atom": "http://www.w3.org/2005/Atom",
      "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "fleurdeclipse-site/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def minutes(d):
    d = (d or "").strip()
    if not d: return ""
    parts = [int(p) for p in d.split(":")] if ":" in d else [int(float(d))]
    s = 0
    for p in parts: s = s * 60 + p
    return f"{max(1, round(s / 60))} min"

def resume(txt, n=160):
    t = html.unescape(re.sub(r"<[^>]+>", " ", txt or ""))
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n: return t
    cut = t[:n].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + "…"

def podcast(url):
    root = ET.fromstring(get(url))
    out = []
    for it in root.iter("item"):
        out.append({
            "d": parsedate_to_datetime(it.findtext("pubDate")).date().isoformat(),
            "t": (it.findtext("title") or "").strip(),
            "x": resume(it.findtext("description")),
            "m": minutes(it.findtext("itunes:duration", namespaces=NS)),
            "u": (it.findtext("link") or "").strip(),
        })
        if len(out) >= N_EPS: break
    return out

def youtube():
    root = ET.fromstring(get(YOUTUBE))
    out = []
    for e in root.findall("atom:entry", NS):
        out.append({"id": e.findtext("yt:videoId", namespaces=NS),
                    "t": e.findtext("atom:title", namespaces=NS),
                    "d": (e.findtext("atom:published", namespaces=NS) or "")[:10]})
        if len(out) >= N_VIDS: break
    return out

data = {}
for key, url in PODCASTS.items():
    try: data[key] = podcast(url)
    except Exception as ex: print("podcast", key, ex)
try: data["vids"] = youtube()
except Exception as ex: print("youtube", ex)
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print({k: len(v) for k, v in data.items()})
