"""
Layer definitions for the Civilization Probability Calculator.

Each layer contains a list of factors with:
  (key, description, low, mid, high, is_log_scale)

- low/mid/high correspond to pessimistic/best-guess/optimistic estimates
- is_log_scale=True means the factor spans orders of magnitude and
  should be adjusted logarithmically (e.g. abiogenesis: 10^-40 to 10^-1)
"""

LAYERS = [
    {
        "name": "Cosmic Scale",
        "desc": "How big is the playground?",
        "color_idx": 1,
        "is_count": True,
        "factors": [
            # Conselice et al. 2016, ApJ 830:83
            ("N_stars",         "Stars in observable universe", 1e23, 1e24, 2e24, True),
            # Lineweaver & Chopra 2012
            ("f_suitable_star", "Suitable stars (F/G/K)",       0.15, 0.22, 0.30, False),
        ],
    },
    {
        "name": "Planetary Conditions",
        "desc": "Getting an Earth-like planet",
        "color_idx": 2,
        "factors": [
            # Bryson et al. 2021, AJ 161:36
            ("f_rocky_hz",        "Rocky planet in hab. zone",  0.10, 0.20, 0.30, False),
            # Fulton et al. 2017, AJ 154:109
            ("f_right_mass",      "Right mass (0.5-2 M Earth)", 0.15, 0.25, 0.40, False),
            # Canup 2004, Icarus 168:433
            ("f_large_moon",      "Stabilising large moon",     0.01, 0.05, 0.10, False),
            # Driscoll & Bercovici 2014
            ("f_magnetic_field",  "Protective magnetic field",  0.15, 0.30, 0.50, False),
            # Raymond et al. 2004, Icarus 168:1
            ("f_water",           "Sufficient water delivery",  0.10, 0.20, 0.35, False),
            # Valencia et al. 2007, ApJ 670:L45
            ("f_plate_tectonics", "Active plate tectonics",     0.05, 0.15, 0.25, False),
        ],
    },
    {
        "name": "Stellar Stability",
        "desc": "Billions of years undisturbed",
        "color_idx": 3,
        "factors": [
            ("f_star_stable",         "Star stable >4 Gyr",           0.50, 0.60, 0.75, False),
            # Chambers 2001, Icarus 152:205
            ("f_orbit_stable",        "No orbital disruption",        0.60, 0.80, 0.90, False),
            # Abramov & Mojzsis 2009, Nature 459:419
            ("f_survive_bombardment", "Survives bombardment",         0.50, 0.70, 0.85, False),
            # Piran & Jimenez 2014, PRL 113:231102
            ("f_no_grb",              "No sterilising GRB/supernova", 0.70, 0.85, 0.95, False),
        ],
    },
    {
        "name": "Abiogenesis",
        "desc": "Life from chemistry",
        "color_idx": 4,
        "factors": [
            # Miller-Urey 1953; Koga & Naraoka 2017
            ("f_prebiotic_chem", "Prebiotic chemistry available", 0.30, 0.50, 0.80, False),
            # Carter 1983 (pessimistic) to Scharf & Cronin 2016 PNAS (mid)
            # Spans ~40 orders of magnitude — THE biggest unknown
            ("f_abiogenesis",    "Abiogenesis event occurs",      1e-40, 1e-15, 1e-1, True),
        ],
    },
    {
        "name": "Complex Life",
        "desc": "Prokaryotes to multicellular",
        "color_idx": 5,
        "factors": [
            # Knoll 2003
            ("f_prokaryote_survives", "Prokaryotes persist Gyrs",  0.60, 0.80, 0.95, False),
            # Lane & Martin 2010, Nature 467:929
            ("f_eukaryogenesis",      "Eukaryogenesis occurs",     0.001, 0.05, 0.10, False),
            # Knoll 2011
            ("f_multicellular",       "Multicellularity evolves",  0.01, 0.10, 0.20, False),
            # Erwin et al. 2011, Science 334:1091
            ("f_diversification",     "Cambrian-like explosion",   0.05, 0.15, 0.30, False),
        ],
    },
    {
        "name": "Intelligence",
        "desc": "Brains are expensive luxuries",
        "color_idx": 6,
        "factors": [
            # Lineweaver 2009
            ("f_large_brain",         "Tool-using species evolves",  0.005, 0.02, 0.05, False),
            # Raup & Sepkoski 1982, Science 215:1501
            ("f_survive_extinctions", "Survives mass extinctions",   0.30, 0.50, 0.70, False),
            # Hauser, Chomsky, Fitch 2002, Science 298:1569
            ("f_language",            "Language & abstract thought", 0.05, 0.20, 0.50, False),
        ],
    },
    {
        "name": "Technological Civilization",
        "desc": "Smart primates to radio telescopes",
        "color_idx": 7,
        "factors": [
            # Diamond 1997
            ("f_agriculture", "Agriculture transition",    0.30, 0.50, 0.70, False),
            ("f_science",     "Science & technology",      0.10, 0.25, 0.50, False),
            # Ord 2020, 'The Precipice'
            ("f_survive",     "Survives to be detectable", 0.20, 0.50, 0.80, False),
        ],
    },
]
