from typing import Any, Dict, Optional, List
import re, unicodedata
from types import SimpleNamespace
from rapidfuzz import process, fuzz

from .live_football import search_team as lf_search_team, list_teams as lf_list_teams, get_h2h as lf_get_h2h, get_injuries as lf_get_injuries, recent_fixtures as lf_recent_fixtures

_STRIP_TOKENS = r'\b(fc|cf|sc|sk|fk|ac|afc|ud|cd|sv|if|s\.c\.|f\.c\.)\b'

_ALIAS: Dict[str, str] = {
    "man city": "Manchester City",
    "man utd": "Manchester United",
    "psg": "Paris Saint Germain",
    "inter milan": "Inter",
    "club brugge": "Club Brugge KV",
    "fc kopenhagen": "FC Copenhagen",
    "kobenhavn": "FC Copenhagen",
    "københavn": "FC Copenhagen",
    "eintracht frank": "Eintracht Frankfurt",
    "cska moscow": "CSKA Moscow",
}

def _norm(s: str) -> str:
    s = (s or "").strip().lower()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(_STRIP_TOKENS, " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def _apply_alias(s: str) -> str:
    n = _norm(s)
    return _ALIAS.get(n, s)

def search_team(name: str, country: Optional[str]=None, league_id: Optional[int]=None) -> Optional[Dict[str,Any]]:
    if not name: return None
    # try original
    try:
        m = lf_search_team(name)
        if m: return m
    except Exception: pass
    # alias
    an = _apply_alias(name)
    if an and an!=name:
        try:
            m = lf_search_team(an)
            if m: return m
        except Exception: pass
    # normalized
    nn = _norm(name)
    if nn and nn!=_norm(an):
        try:
            m = lf_search_team(nn)
            if m: return m
        except Exception: pass
    return None

def list_league_teams(country: Optional[str]=None, league_code: Optional[str]=None, season: Optional[int]=None) -> List[Dict[str,Any]]:
    try:
        return lf_list_teams(country=country, league_code=league_code, season=season) or []
    except Exception:
        return []

def suggest_teams(q: str, country: Optional[str]=None, league_code: Optional[str]=None, season: Optional[int]=None) -> List[Dict[str,Any]]:
    # 1) API direct
    direct = []
    try:
        m = lf_search_team(q)
        if m:
            t = m.get("team",{}); c = m.get("country",{})
            direct.append({"id": t.get("id"), "name": t.get("name"), "country": c.get("name") or m.get("country")})
    except Exception:
        pass
    # 2) list from league/country and fuzzy match
    pool = list_league_teams(country=country, league_code=league_code, season=season)
    names = [p["name"] for p in pool]
    sc = process.extract(q, names, scorer=fuzz.WRatio, limit=20)
    seen=set([(d["id"], d["name"]) for d in direct])
    for nm,score,idx in sc:
        if score < 70: continue
        item = pool[idx]
        key=(item["id"], item["name"])
        if key in seen: continue
        seen.add(key)
        direct.append(item)
    return direct

def recent_fixtures(team_id: int, season: int, last: int = 6):
    try: return lf_recent_fixtures(team_id, season, last=last) or []
    except Exception: return []

def get_injuries(team_id: int, season: int):
    try: return lf_get_injuries(team_id, season) or []
    except Exception: return []

def get_h2h(home_id: int, away_id: int, last: int = 5):
    try: return lf_get_h2h(home_id, away_id, last=last) or []
    except Exception: return []

sources = SimpleNamespace(
    search_team=search_team,
    list_league_teams=list_league_teams,
    suggest_teams=suggest_teams,
    get_h2h=get_h2h,
    get_injuries=get_injuries,
    recent_fixtures=recent_fixtures,
)
