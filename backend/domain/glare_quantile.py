"""Fit the upper-tail glare response and reject predictive extrapolation."""
from hashlib import sha256
import json

import numpy as np
from sklearn.linear_model import QuantileRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from core.errors import DomainError


def run(rows,zone,angle):
    columns=("incident_klx","sun_deg","board_angle_deg")
    x=np.array([[r[col] for col in columns] for r in rows],dtype=float)
    if len(x)<18 or min(len(set(x[:,i])) for i in range(3))<3:
        raise DomainError(409,"Orientation calibration needs at least 18 varied bench conditions")
    target=np.array([[zone["design_incident_klx"],zone["design_sun_deg"],angle]],dtype=float)
    if np.any(target<x.min(axis=0)) or np.any(target>x.max(axis=0)):
        raise DomainError(409,"Facade peak conditions exceed the tested orientation envelope")
    q=make_pipeline(StandardScaler(),QuantileRegressor(quantile=.90,alpha=.05,solver="highs"))
    q.fit(x,[r["measured_lux"] for r in rows])
    prediction=max(0,float(q.predict(target)[0]))
    digest=sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return round(prediction,3),digest
