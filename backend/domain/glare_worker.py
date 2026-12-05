"""Persist distinct upper-quantile predictions across floor zones."""
from domain import curve_reference,facade_catalog,glare_quantile,pilot_plans


def evidence(conn,code):
    return conn.execute("SELECT * FROM zone_quantiles WHERE pilot=%s ORDER BY zone",(code,)).fetchall()


def estimate(conn,code):
    plan=pilot_plans.fetch(conn,code,lock=True,phase="queued")
    for zone in facade_catalog.zones(conn,plan["building"]):
        samples=curve_reference.samples(conn,zone["orientation"])
        score,digest=glare_quantile.run(samples,zone,plan["board_angle_deg"])
        conn.execute("INSERT INTO zone_quantiles(pilot,zone,q90_lux,reference_count,training_digest) "
                     "VALUES (%s,%s,%s,%s,%s)",(code,zone["code"],score,len(samples),digest))
    conn.execute("UPDATE facade_pilots SET phase='predicted' WHERE code=%s",(code,))
    return {"quantiles":evidence(conn,code)}
