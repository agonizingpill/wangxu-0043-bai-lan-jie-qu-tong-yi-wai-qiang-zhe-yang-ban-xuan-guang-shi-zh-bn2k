"""Capture installed mockup evidence and sign the facade's fixed panel angle."""
from fastapi import APIRouter,Depends
from core.access import allow
from core.db import transaction
from core.errors import DomainError
from domain import actual_mockup,approval_book,facade_catalog,pilot_plans

router=APIRouter(prefix="/pilots/{code}",tags=["Field mockup and facade approvals"])


@router.post("/measurements",status_code=201)
def add(code:facade_catalog.Code,data:actual_mockup.Measurement,user=Depends(allow("operator"))):
    with transaction() as conn:
        return actual_mockup.record(conn,pilot_plans.fetch(conn,code,lock=True,phase="predicted"),data,user["username"])


@router.get("/measurements")
def get(code:facade_catalog.Code,_user=Depends(allow())):
    with transaction() as conn:
        pilot_plans.fetch(conn,code)
        return {"measurements":actual_mockup.evidence(conn,code)}


@router.post("/approval",status_code=201)
def approve(code:facade_catalog.Code,data:approval_book.Approval,user=Depends(allow("admin"))):
    with transaction() as conn:
        return approval_book.approve(conn,pilot_plans.fetch(conn,code,lock=True,phase="predicted"),data,user["username"])


@router.get("/approval")
def approval(code:facade_catalog.Code,_user=Depends(allow())):
    with transaction() as conn:
        pilot_plans.fetch(conn,code)
        row=conn.execute("SELECT * FROM approved_board_plans WHERE pilot=%s",(code,)).fetchone()
        if row is None:
            raise DomainError(404,"No angle approval issued")
        return row
