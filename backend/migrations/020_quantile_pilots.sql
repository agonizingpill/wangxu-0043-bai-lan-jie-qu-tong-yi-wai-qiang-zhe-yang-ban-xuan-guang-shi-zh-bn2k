CREATE TABLE reference_glare (
    tag text PRIMARY KEY, orientation text NOT NULL CHECK(orientation IN ('east','west')),
    incident_klx integer NOT NULL CHECK(incident_klx>0),
    sun_deg integer NOT NULL CHECK(sun_deg>0),
    board_angle_deg integer NOT NULL CHECK(board_angle_deg BETWEEN 0 AND 85),
    measured_lux integer NOT NULL CHECK(measured_lux>=0)
);
CREATE TABLE facade_pilots (
    code text PRIMARY KEY, building text NOT NULL REFERENCES buildings(code),
    board_angle_deg integer NOT NULL CHECK(board_angle_deg BETWEEN 0 AND 85),
    blade_length_cm integer NOT NULL CHECK(blade_length_cm>0),
    phase text NOT NULL DEFAULT 'queued' CHECK(phase IN ('queued','predicted','approved'))
);
CREATE TABLE zone_quantiles (
    pilot text NOT NULL REFERENCES facade_pilots(code), zone text NOT NULL REFERENCES facade_zones(code),
    q90_lux double precision NOT NULL CHECK(q90_lux>=0), reference_count integer NOT NULL CHECK(reference_count>=18),
    training_digest text NOT NULL CHECK(length(training_digest)=64),
    PRIMARY KEY(pilot,zone)
);
