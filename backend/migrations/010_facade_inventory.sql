CREATE TABLE buildings (
    code text PRIMARY KEY, street_label text NOT NULL
);
CREATE TABLE facade_zones (
    code text PRIMARY KEY, building text NOT NULL REFERENCES buildings(code),
    floor integer NOT NULL CHECK(floor BETWEEN 1 AND 80),
    orientation text NOT NULL CHECK(orientation IN ('east','west')),
    design_incident_klx integer NOT NULL CHECK(design_incident_klx>0),
    design_sun_deg integer NOT NULL CHECK(design_sun_deg>0),
    window_limit_lux integer NOT NULL CHECK(window_limit_lux>0),
    main_entry boolean NOT NULL,
    entry_clearance_cm integer,
    entry_open_deg integer,
    entry_limit_lux integer,
    CHECK((entry_clearance_cm IS NOT NULL AND entry_open_deg IS NOT NULL AND entry_limit_lux IS NOT NULL)=main_entry),
    CHECK(NOT main_entry OR (floor=1 AND entry_clearance_cm>0 AND entry_open_deg BETWEEN 60 AND 180 AND entry_limit_lux>0))
);
CREATE UNIQUE INDEX one_main_entry ON facade_zones(building) WHERE main_entry;
