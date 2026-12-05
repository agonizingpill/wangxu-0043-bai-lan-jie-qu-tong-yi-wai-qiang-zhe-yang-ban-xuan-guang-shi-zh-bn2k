"""Record street orientation, floor heights and physical entrance clearances."""
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel,Field,StringConstraints
from core.errors import DomainError

Code=Annotated[str,StringConstraints(pattern=r"^[A-Z0-9][A-Z0-9-]{2,35}$")]


class Orientation(StrEnum):
    east="east"
    west="west"


class BuildingInput(BaseModel):
    code:Code
    street_label:Annotated[str,StringConstraints(strip_whitespace=True,min_length=3,max_length=100)]


class ZoneInput(BaseModel):
    code:Code
    floor:int=Field(ge=1,le=80,strict=True)
    orientation:Orientation
    design_incident_klx:int=Field(ge=1,le=150,strict=True)
    design_sun_deg:int=Field(ge=1,le=85,strict=True)
    window_limit_lux:int=Field(ge=1,le=30_000,strict=True)
    entry_clearance_cm:int|None=Field(default=None,ge=1,le=300,strict=True)
    entry_open_deg:int|None=Field(default=None,ge=60,le=180,strict=True)
    entry_limit_lux:int|None=Field(default=None,ge=1,le=30_000,strict=True)


def register(conn,data):
    return conn.execute("INSERT INTO buildings(code,street_label) VALUES (%s,%s) RETURNING *",
                        (data.code,data.street_label)).fetchone()


def building(conn,code,*,lock=False):
    result=conn.execute("SELECT * FROM buildings WHERE code=%s"+(" FOR UPDATE" if lock else " FOR SHARE"),
                        (code,)).fetchone()
    if result is None:
        raise DomainError(404,"Facade building not surveyed")
    return result


def zones(conn,code):
    return conn.execute("SELECT * FROM facade_zones WHERE building=%s ORDER BY floor,code",(code,)).fetchall()


def register_zone(conn,code,data):
    building(conn,code,lock=True)
    if conn.execute("SELECT 1 FROM facade_pilots WHERE building=%s LIMIT 1",(code,)).fetchone():
        raise DomainError(409,"Freeze floor survey geometry after the first pilot")
    values=[data.entry_clearance_cm,data.entry_open_deg,data.entry_limit_lux]
    entry=all(v is not None for v in values)
    if (not entry and any(v is not None for v in values)) or (entry and data.floor!=1):
        raise DomainError(409,"Main entrance requires all measurements at ground level")
    params={**data.model_dump(mode="json"),"building":code,"entry":entry}
    return conn.execute(
        "INSERT INTO facade_zones(code,building,floor,orientation,design_incident_klx,design_sun_deg,window_limit_lux,"
        "main_entry,entry_clearance_cm,entry_open_deg,entry_limit_lux) VALUES (%(code)s,%(building)s,%(floor)s,"
        "%(orientation)s,%(design_incident_klx)s,%(design_sun_deg)s,%(window_limit_lux)s,%(entry)s,"
        "%(entry_clearance_cm)s,%(entry_open_deg)s,%(entry_limit_lux)s) RETURNING *",params,
    ).fetchone()
