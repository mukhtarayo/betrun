import os, requests
from typing import Any, Dict, List, Optional

API_KEY = os.getenv("APISPORTS_KEY")
BASE = "https://v3.football.api-sports.io"

def _headers():
    return {"x-apisports-key": API_KEY} if API_KEY else {}

def search_team(name: str) -> Optional[Dict[str,Any]]:
    if not API_KEY: return None
    r = requests.get(f"{BASE}/teams", params={"search": name}, headers=_headers(), timeout=15)
    r.raise_for_status()
    data = r.json().get("response",[])
    return data[0] if data else None

def list_teams(country: Optional[str]=None, league_code: Optional[str]=None, season: Optional[int]=None) -> List[Dict[str,Any]]:
    if not API_KEY: return []
    params = {}
    if league_code and season:
        params["league"] = league_code
        params["season"] = season
    elif country:
        params["country"] = country
    r = requests.get(f"{BASE}/teams", params=params, headers=_headers(), timeout=20)
    r.raise_for_status()
    items = r.json().get("response",[])
    out=[]
    for it in items:
        t = it.get("team",{})
        c = it.get("country",{})
        out.append({"id": t.get("id"), "name": t.get("name"), "country": c.get("name") or it.get("country")})
    return out

def recent_fixtures(team_id: int, season: int, last: int = 6):
    if not API_KEY: return []
    r = requests.get(f"{BASE}/fixtures", params={"team": team_id, "season": season, "last": last}, headers=_headers(), timeout=20)
    r.raise_for_status()
    return r.json().get("response", [])

def get_injuries(team_id: int, season: int):
    if not API_KEY: return []
    r = requests.get(f"{BASE}/injuries", params={"team": team_id, "season": season}, headers=_headers(), timeout=20)
    r.raise_for_status()
    return r.json().get("response", [])

def get_h2h(home_id: int, away_id: int, last: int = 5):
    if not API_KEY: return []
    r = requests.get(f"{BASE}/fixtures/headtohead", params={"h2h": f"{home_id}-{away_id}", "last": last}, headers=_headers(), timeout=20)
    r.raise_for_status()
    return r.json().get("response", [])
