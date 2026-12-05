CREATE TABLE actual_mockups (
    pilot text NOT NULL, zone text NOT NULL,
    plane text NOT NULL CHECK(plane IN ('window','main_entry')),
    tag text NOT NULL UNIQUE,
    solar_incident_klx integer NOT NULL CHECK(solar_incident_klx>0),
    measured_lux integer NOT NULL CHECK(measured_lux>=0),
    field_door_open_deg integer CHECK(field_door_open_deg BETWEEN 0 AND 180),
    checked_by text NOT NULL REFERENCES users(username),
    PRIMARY KEY(pilot,zone,plane),
    FOREIGN KEY(pilot,zone) REFERENCES zone_quantiles(pilot,zone),
    CHECK((field_door_open_deg IS NOT NULL)=(plane='main_entry'))
);
CREATE TABLE approved_board_plans (
    pilot text PRIMARY KEY REFERENCES facade_pilots(code), memo_ref text NOT NULL UNIQUE,
    entry_measurement text NOT NULL REFERENCES actual_mockups(tag),
    board_angle_deg integer NOT NULL,
    approved_by text NOT NULL REFERENCES users(username)
);
