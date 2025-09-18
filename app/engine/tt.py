from typing import Dict, Any

def analyze_tt_match(payload: Dict[str, Any]) -> Dict[str, Any]:
    a = payload.get("player_a","A")
    b = payload.get("player_b","B")
    odds = payload.get("odds",{})
    # Minimal: implied from odds
    vmA = 1.0/(odds.get("A") or 1e9)
    vmB = 1.0/(odds.get("B") or 1e9)
    sel = "A" if vmA>=vmB else "B"
    status = "FINAL_PICK" if max(vmA,vmB) - min(vmA,vmB) > 0.05 else "SKIPPED"
    return {
        "sport":"tt",
        "player_a": a, "player_b": b,
        "value_mode": {"implied_percent":{"A": round(vmA*100,2), "B": round(vmB*100,2)}},
        "selection": sel,
        "remark": "Placeholder tennis model",
        "status": status
    }
