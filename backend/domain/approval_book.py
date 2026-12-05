"""Approve only a coherent upper-quantile estimate with actual entrance swing and floor tests."""
from pydantic import BaseModel
from core.errors import DomainError
from domain import actual_mockup,facade_catalog as cat,glare_worker,pilot_plans


class Approval(BaseModel):
    memo_ref:cat.Code


def approve(conn,plan,data,actor):
    zones=cat.zones(conn,plan["building"])
    entrance=pilot_plans.swing_clearance(zones,plan["board_angle_deg"],plan["blade_length_cm"])
    estimates={r["zone"]:r["q90_lux"] for r in glare_worker.evidence(conn,plan["code"])}
    reports={(r["zone"],r["plane"]):r for r in actual_mockup.evidence(conn,plan["code"])}
    entry=reports.get((entrance["code"],"main_entry"))
    if entry is None:
        raise DomainError(409,"The main entrance still needs an eye-level glare and door swing retest")
    if entry["field_door_open_deg"]<entrance["entry_open_deg"] or entry["measured_lux"]>entrance["entry_limit_lux"]:
        raise DomainError(409,"Physical entrance glare or door swing failed the mockup")
    for zone in zones:
        report=reports.get((zone["code"],"window"))
        if report is None or max(report["measured_lux"],estimates[zone["code"]])>zone["window_limit_lux"]:
            raise DomainError(409,"Each floor needs passing observed and predicted glare for the board angle")
    history=conn.execute(
        "INSERT INTO approved_board_plans(pilot,memo_ref,entry_measurement,board_angle_deg,approved_by) "
        "VALUES (%s,%s,%s,%s,%s) RETURNING *",
        (plan["code"],data.memo_ref,entry["tag"],plan["board_angle_deg"],actor),
    ).fetchone()
    conn.execute("UPDATE facade_pilots SET phase='approved' WHERE code=%s",(plan["code"],))
    return history
