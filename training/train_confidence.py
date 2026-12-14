"""Train in memory on three disjoint group sets; no customer data bundled."""
def train(rows, *, use_xgb=False):
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.frozen import FrozenEstimator  # require compatible approved sklearn
    from sklearn.metrics import brier_score_loss
    groups={s:{r["lineage"] for r in rows if r["split"]==s} for s in ("train","calibrate","test")}
    if any(not g for g in groups.values()) or any(groups[a]&groups[b] for a,b in
       (("train","calibrate"),("train","test"),("calibrate","test"))):
        raise ValueError("disjoint nonempty groups required")
    def split(s):
        rs=[r for r in rows if r["split"]==s]
        x=np.asarray([r["features"] for r in rs],dtype=float)
        y=np.asarray([r["correct"] for r in rs],dtype=int)
        if not np.isfinite(x).all() or set(y)!={0,1}: raise ValueError("invalid split")
        return x,y
    X,y=split("train"); C,cy=split("calibrate"); T,ty=split("test")
    if use_xgb:
        from xgboost import XGBClassifier
        model=XGBClassifier(max_depth=3,n_estimators=100,learning_rate=.05,random_state=42,n_jobs=2)
    else:
        model=LogisticRegression(max_iter=1000)
    model.fit(X,y)
    calibrated=CalibratedClassifierCV(FrozenEstimator(model),method="sigmoid")
    calibrated.fit(C,cy)
    probs=calibrated.predict_proba(T)[:,1]
    return calibrated, {"brier":float(brier_score_loss(ty,probs)),"test_n":len(ty)}
