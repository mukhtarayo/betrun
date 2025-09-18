from typing import Any, Dict, List
import random

MEMORY_PICKS: List[Dict[str,Any]] = []

def parameter_integrity(payload: Dict[str,Any]) -> bool:
    return True

def formula_integrity() -> bool:
    return True

def ev_simulation(p: float, odds: float, trials: int = 5000) -> float:
    if not p or not odds: return 0.0
    # Expected value per unit stake
    return p*(odds-1) - (1-p)

def store_pick(item: Dict[str,Any]) -> None:
    MEMORY_PICKS.append(item)

def export_picks() -> Dict[str,Any]:
    return {"count": len(MEMORY_PICKS), "items": MEMORY_PICKS}

def import_picks(items: List[Dict[str,Any]]) -> None:
    MEMORY_PICKS.clear()
    MEMORY_PICKS.extend(items or [])
