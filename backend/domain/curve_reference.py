"""Collect calibrated bench glare at the face's orientation, incidence and panel angle."""
from pydantic import BaseModel,Field
from domain import facade_catalog as cat


class BenchReading(BaseModel):
    tag:cat.Code
    orientation:cat.Orientation
    incident_klx:int=Field(ge=1,le=150,strict=True)
    sun_deg:int=Field(ge=1,le=85,strict=True)
    board_angle_deg:int=Field(ge=0,le=85,strict=True)
    measured_lux:int=Field(ge=0,le=100_000,strict=True)


def add(conn,data):
    return conn.execute(
        "INSERT INTO reference_glare(tag,orientation,incident_klx,sun_deg,board_angle_deg,measured_lux) "
        "VALUES (%(tag)s,%(orientation)s,%(incident_klx)s,%(sun_deg)s,%(board_angle_deg)s,%(measured_lux)s) "
        "RETURNING *",data.model_dump(mode="json"),
    ).fetchone()


def samples(conn,orientation):
    return conn.execute(
        "SELECT * FROM reference_glare WHERE orientation=%s ORDER BY tag LIMIT 300",(orientation,),
    ).fetchall()
