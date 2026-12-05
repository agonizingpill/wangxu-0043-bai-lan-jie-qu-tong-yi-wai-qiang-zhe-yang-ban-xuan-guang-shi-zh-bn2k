"""Bench observations, pilot scheduling and prediction for target floor zones."""
from fastapi import APIRouter,Depends
from core.access import allow
from core.db import transaction
from domain import curve_reference,facade_catalog,glare_worker,pilot_plans

router=APIRouter(tags=["Quantile glare pilots"])


@router.post("/glare-reference",status_code=201)
def register(data:curve_reference.BenchReading,_user=Depends(allow("admin"))):
    with transaction() as conn:
        return curve_reference.add(conn,data)


@router.post("/pilots",status_code=202)
def run(data:pilot_plans.PlanInput,_user=Depends(allow("operator","admin"))):
    with transaction() as conn:
        return pilot_plans.create(conn,data)


@router.get("/pilots/{code}")
def detail(code:facade_catalog.Code,_user=Depends(allow())):
    with transaction() as conn:
        return {"pilot":pilot_plans.fetch(conn,code),"quantiles":glare_worker.evidence(conn,code)}
