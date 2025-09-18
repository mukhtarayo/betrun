from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os

from app.engine.football import analyze_football_match, SUPPORTED_MARKETS
from app.engine.tt import analyze_tt_match
from app.engine.audit import export_picks, import_picks, store_pick, MEMORY_PICKS
from app.engine.adapters import sources as src

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

@app.get("/")
def index():
    return render_template("index.html", supported_markets=SUPPORTED_MARKETS)

@app.get("/healthz")
def healthz():
    return "ok", 200

@app.get("/env_status")
def env_status():
    present = {k: bool(os.getenv(k)) for k in ["APISPORTS_KEY","STRICT_TEAM_MATCH"]}
    return jsonify(present)

# ---------- suggestions ----------
@app.get("/suggest/team")
def suggest_team():
    q = request.args.get("q","").strip()
    country = request.args.get("country")
    league = request.args.get("league")
    season = request.args.get("season", type=int)
    out = src.suggest_teams(q, country=country, league_code=league, season=season) if q else []
    return jsonify({"query": q, "results": out[:12]})

@app.get("/suggest/player")
def suggest_player():
    q = request.args.get("q","").strip()
    # placeholder, wire to provider later
    return jsonify({"query": q, "results": []})

# ---------- debug ----------
@app.get("/debug/team")
def debug_team():
    name = request.args.get("name","").strip()
    if not name:
        return jsonify({"error":"?name required"}), 400
    meta = src.search_team(name)
    return jsonify(meta or {"found": False})

@app.get("/debug/league-teams")
def league_teams():
    country = request.args.get("country")
    league_code = request.args.get("league")
    season = request.args.get("season", type=int)
    items = src.list_league_teams(country=country, league_code=league_code, season=season)
    return jsonify({"count": len(items), "items": items})

@app.get("/debug/fixtures")
def debug_fixtures():
    team_id = request.args.get("team_id", type=int)
    season = request.args.get("season", type=int, default=2025)
    if not team_id:
        return jsonify({"error":"?team_id required"}), 400
    f = src.recent_fixtures(team_id, season, last=6)
    return jsonify({"count": len(f), "fixtures": f})

# ---------- analyzers ----------
@app.post("/analyze/football")
def analyze_football():
    payload = request.get_json(force=True, silent=True) or {}
    result = analyze_football_match(payload)
    store_pick(result)
    return jsonify(result)

@app.post("/analyze/tt")
def analyze_tt():
    payload = request.get_json(force=True, silent=True) or {}
    result = analyze_tt_match(payload)
    store_pick(result)
    return jsonify(result)

@app.get("/export")
def export_json():
    return jsonify(export_picks())

@app.post("/import")
def import_json():
    data = request.get_json(force=True, silent=True) or {}
    import_picks(data.get("items", []))
    return jsonify({"status":"ok","count":len(MEMORY_PICKS)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
