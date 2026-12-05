"""Record on-site mockup lux on the floor plane and the entrance eye-level plane."""
from enum import StrEnum
from pydantic import BaseModel,Field
from core.errors import DomainError
from domain import facade_catalog as cat


class Plane(StrEnum):
    window="window"
    main_entry="main_entry"


class Measurement(BaseModel):
    zone:cat.Code
    plane:Plane
    tag:cat.Code
    measured_angle_deg:int=Field(ge=0,le=85,strict=True)
    solar_incident_klx:int=Field(ge=1,le=150,strict=True)
    measured_lux:int=Field(ge=0,le=100_000,strict=True)
    field_door_open_deg:int|None=Field(default=None,ge=0,le=180,strict=True)


def record(conn,plan,data,actor):
    zones={item["code"]:item for item in cat.zones(conn,plan["building"])}
    zone=zones.get(data.zone)
    if zone is None:
        raise DomainError(409,"Mockup does not belong to this facade pilot")
    if data.measured_angle_deg!=plan["board_angle_deg"]:
        raise DomainError(409,"Retest only the board angle physically proposed for this pilot")
    if 10*data.solar_incident_klx<7*zone["design_incident_klx"]:
        raise DomainError(409,"The retest is too dim to verify the design glare envelope")
    entrance=data.plane==Plane.main_entry
    if entrance and (not zone["main_entry"] or data.field_door_open_deg is None):
        raise DomainError(409,"Eye-level entrance retest needs the actual door opening angle")
    if not entrance and data.field_door_open_deg is not None:
        raise DomainError(422,"Door angle belongs only to a main-entrance retest")
    return conn.execute(
        "INSERT INTO actual_mockups(pilot,zone,plane,tag,solar_incident_klx,measured_lux,field_door_open_deg,checked_by) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *",
        (plan["code"],data.zone,data.plane.value,data.tag,data.solar_incident_klx,data.measured_lux,
         data.field_door_open_deg,actor),
    ).fetchone()


def evidence(conn,code):
    return conn.execute("SELECT * FROM actual_mockups WHERE pilot=%s ORDER BY zone,plane",(code,)).fetchall()
