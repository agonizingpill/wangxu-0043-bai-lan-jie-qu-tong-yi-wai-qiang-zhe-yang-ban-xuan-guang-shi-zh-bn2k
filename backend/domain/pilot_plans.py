"""Schedule a single shared board profile and screen the entry swing geometry."""
import math

from pydantic import BaseModel,Field
from core.errors import DomainError
from core.jobs import enqueue
from domain import facade_catalog as cat


class PlanInput(BaseModel):
    code:cat.Code
    building:cat.Code
    board_angle_deg:int=Field(ge=0,le=85,strict=True)
    blade_length_cm:int=Field(ge=5,le=200,strict=True)


def swing_clearance(zones,angle,length):
    main=next((r for r in zones if r["main_entry"]),None)
    if main is None:
        raise DomainError(409,"Measure the facade's main entrance before proposing one board angle")
    projection=length*math.sin(math.radians(angle))
    if projection>main["entry_clearance_cm"]:
        raise DomainError(409,"Board projection enters the reserved main-door opening envelope")
    return main


def create(conn,data):
    cat.building(conn,data.building,lock=True)
    swing_clearance(cat.zones(conn,data.building),data.board_angle_deg,data.blade_length_cm)
    row=conn.execute(
        "INSERT INTO facade_pilots(code,building,board_angle_deg,blade_length_cm) "
        "VALUES (%(code)s,%(building)s,%(board_angle_deg)s,%(blade_length_cm)s) RETURNING *",data.model_dump(),
    ).fetchone()
    return {"pilot":row,"job":enqueue(conn,"estimate_facade_q90",{"code":data.code})}


def fetch(conn,code,*,lock=False,phase=None):
    suffix=" FOR UPDATE" if lock else " FOR SHARE"
    row=conn.execute("SELECT * FROM facade_pilots WHERE code=%s"+suffix,(code,)).fetchone()
    if row is None:
        raise DomainError(404,"Facade pilot not scheduled")
    if phase is not None and row["phase"]!=phase:
        raise DomainError(409,f"Pilot must be {phase} for this action")
    return row
