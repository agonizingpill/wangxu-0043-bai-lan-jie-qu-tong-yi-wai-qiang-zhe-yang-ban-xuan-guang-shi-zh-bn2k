"""Synthetic multi-floor facade, protected entrance and angular bench series."""
def seed(conn):
    conn.execute("INSERT INTO buildings(code,street_label) VALUES ('BUILD-M13','Maple Row 13') ON CONFLICT DO NOTHING")
    conn.execute(
        "INSERT INTO facade_zones(code,building,floor,orientation,design_incident_klx,design_sun_deg,window_limit_lux,"
        "main_entry,entry_clearance_cm,entry_open_deg,entry_limit_lux) VALUES "
        "('LEVEL-1','BUILD-M13',1,'west',52,38,1050,true,34,95,820),"
        "('LEVEL-3','BUILD-M13',3,'east',62,44,1120,false,NULL,NULL,NULL) ON CONFLICT DO NOTHING"
    )
    for face in ("west","east"):
        for i in range(42):
            incoming=24+i*7%48
            sun=22+i*11%38
            angle=15+i*13%36
            pulse=100 if i%7==0 else i%5*9
            measured=420+8*incoming+3*sun-8*angle+pulse+(34 if face=="east" else 0)
            conn.execute(
                "INSERT INTO reference_glare(tag,orientation,incident_klx,sun_deg,board_angle_deg,measured_lux) "
                "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (f"LAB-{face.upper()}-{i+1:02}",face,incoming,sun,angle,measured),
            )
