from typing import Dict
def compute_value_mode(odds: Dict[str, float], wm_pct: Dict[str, float]) -> Dict[str, any]:
    vm_percent = {}
    true_percent = {}
    fair_odds = {}
    edge = {}
    best_sel = None; best_edge = -1
    for k in ["1","X","2"]:
        o = odds.get(k) or 0.0
        if o>0:
            vm = 1.0/o
            vm_percent[k] = vm
            tp = wm_pct.get(k,0.0)
            true_percent[k] = tp
            fair_odds[k] = (1.0/tp) if tp>0 else None
            eg = tp - vm
            edge[k] = eg
            if eg>best_edge:
                best_edge = eg; best_sel = k
        else:
            vm_percent[k]=0.0; true_percent[k]=wm_pct.get(k,0.0); fair_odds[k]=None; edge[k]=-1.0
    efficient = all((edge.get(k,-1.0) < 0.02) for k in edge)
    return {"vm_percent": vm_percent, "true_percent": true_percent, "fair_odds": fair_odds, "edge": edge, "efficient": efficient, "best_edge_sel": best_sel}
