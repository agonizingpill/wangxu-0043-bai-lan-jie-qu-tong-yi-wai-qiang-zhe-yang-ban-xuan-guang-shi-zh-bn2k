"""Inspect vertical facade groups and capture entrance swing geometry."""
from fastapi import APIRouter,Depends
from core.access import allow
from core.db import transaction
from domain import facade_catalog

router=APIRouter(prefix="/facades",tags=["Building facade inventory"])


@router.post("",status_code=201)
def add(data: facade_catalog.BuildingInput,_user=Depends(allow("admin"))):
    with transaction() as conn:
        return facade_catalog.register(conn,data)


@router.get("/{code}/zones")
def zones(code:facade_catalog.Code,_user=Depends(allow())):
    with transaction() as conn:
        return {"building":facade_catalog.building(conn,code),"zones":facade_catalog.zones(conn,code)}


@router.post("/{code}/zones",status_code=201)
def survey(code:facade_catalog.Code,data:facade_catalog.ZoneInput,_user=Depends(allow("admin"))):
    with transaction() as conn:
        return facade_catalog.register_zone(conn,code,data)
