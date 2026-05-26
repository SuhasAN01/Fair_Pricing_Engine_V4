"""
Phase 5: Process Job Descriptions Using Hybrid AI (Urban Sector)
================================================================

  REQ 1 — Three text data sources:
    a) Job Descriptions  → keyword NLP extracts wage signal codes
    b) Worker Profiles   → free-text notes map to skill tier & pay bands
    c) Market Signals    → urgency/demand phrases detected in postings

  REQ 2 — Human-readable wage explanation:
    After wage is computed, explain_wage_urban() generates a sentence like:
    "The suggested wage of ₹1,150 is based on: complex fault (+30%),
     night-shift timing (+50%), govt-licensed technician (+20%)."

  REQ 3 — U1-U6 parameter extraction:
    All 24 sub-parameter codes extracted from text.

HOW IT WORKS:
  Step 1  — Keyword NLP scans job description + title → extracts U1-U6 codes
  Step 2  — Worker profile text → maps to skill tier & certification codes
  Step 3  — Market signal scan → detects demand/urgency language
  Step 4  — Sector 4 multiplier math → computes fair wage
  Step 5  — Legal floor clamp (Karnataka minimum wage)
  Step 6  — Gap analysis vs offered_wage_max
  Step 7  — explain_wage_urban() → human-readable explanation sentence

RUN:
  pip install pandas
  python phase5_urban.py
  python phase5_urban.py --max-rows 50
"""

import json
import os
import re
import sys
import argparse
import pandas as pd
from collections import defaultdict


# ══════════════════════════════════════════════════════════════════════════════
# SECTOR 4 MULTIPLIER TABLES  (PDF Section 7)
# ══════════════════════════════════════════════════════════════════════════════

MULTIPLIERS = {
    # U1 — Job Type & Complexity
    "U1_complexity": {
        "SIM": (1.00, None),
        "MOD": (1.00, None),
        "COM": (1.30, "complex fault (+30%)"),
        "DIA": (1.40, "diagnostic work (+40%)"),
    },
    "U1_premises": {
        "RES": (1.00, None),
        "COM": (1.20, "commercial premises (+20%)"),
        "IND": (1.35, "industrial site (+35%)"),
    },
    "U1_safety": {
        "NON": (1.00, None),
        "LOW": (1.00, None),
        "MED": (1.00, None),
        "HIGH": (1.25, "high safety risk (+25%)"),
    },
    # U2 — Experience & Reputation
    "U2_experience": {
        "BEG": (1.00, None),
        "INT": (1.15, "intermediate experience (+15%)"),
        "EXP": (1.30, "expert experience (+30%)"),
        "MST": (1.50, "master-level experience (+50%)"),
    },
    "U2_certification": {
        "NON": (1.00, None),
        "BTC": (1.10, "trade certification (+10%)"),
        "GOV": (1.20, "govt license (+20%)"),
        "DEG": (1.30, "degree qualification (+30%)"),
    },
    "U2_rating": {
        "LOW": (1.00, None),
        "MED": (1.00, None),
        "HIGH": (1.00, None),
        "TOP":  (1.15, "top customer rating (+15%)"),
    },
    # U3 — Urgency & Timing
    "U3_time": {
        "REG": (1.00, None),
        "SD":  (1.20, "same-day service (+20%)"),
        "2H":  (1.30, "2-hour slot (+30%)"),
        "NOW": (1.40, "immediate call-out (+40%)"),
    },
    "U3_daytime": {
        "DAY": (1.00, None),
        "EVN": (1.20, "evening hours (+20%)"),
        "NGT": (1.50, "night-shift timing (+50%)"),
    },
    "U3_holiday": {
        "N":   (1.00, None),
        "WK":  (1.25, "weekend service (+25%)"),
        "PH":  (1.50, "public holiday (+50%)"),
    },
    # U5 — Tools & Equipment
    "U5_tools": {
        "BAS": (1.00, None),
        "ADV": (1.10, "advanced toolkit (+10%)"),
        "SPC": (1.20, "specialised equipment (+20%)"),
    },
    "U5_diagnostic": {
        "NON": (1.00, None),
        "MM":  (1.00, None),
        "TH":  (1.15, "thermal diagnostic gear (+15%)"),
        "SPC": (1.15, "specialised diagnostics (+15%)"),
    },
    # U6 — Platform / Channel
    "U6_channel": {
        "DIR": (1.00, None),
        "APP": (0.85, "aggregator platform deduction (-15%)"),
        "REF": (1.00, None),
        "SOC": (1.00, None),
    },
    "U6_customer": {
        "IND": (1.00, None),
        "COR": (1.20, "corporate client (+20%)"),
        "BLD": (1.25, "builder/developer client (+25%)"),
    },
}

FLAT_ADDONS = {
    "U4_distance": {"PRO": 0, "MOD": 100, "DIS": 200, "EXD": 300},
    "U4_vehicle":  {"N": 0, "2W": 50, "4W": 100},
}
FLAT_ADDON_LABELS = {
    "MOD": "travel 5-15km (+₹100)",
    "DIS": "travel 15-30km (+₹200)",
    "EXD": "outstation travel (+₹300)",
    "2W":  "own two-wheeler (+₹50)",
    "4W":  "own vehicle/van (+₹100)",
}
COMMISSION_PCT = {"N": 0, "10": 10, "15": 15, "20+": 20}

WELFARE_TIERS = [(500, 0.01), (1000, 0.02), (2000, 0.03),
                 (5000, 0.04), (float("inf"), 0.05)]

URBAN_MIN_WAGE = 250.0   # ₹ per job / per point floor

# ── Inferred fields from service code ─────────────────────────────────────────
SERVICE_SKILL = {
    "ELEC": "Skilled",       "PLUM": "Skilled",
    "AC":   "Skilled",       "APPL": "Skilled",
    "CARP": "Semi-Skilled",  "WELD": "Skilled",
    "TILE": "Semi-Skilled",  "DRIV": "Semi-Skilled",
    "DLVR": "Unskilled",     "ELEV": "Highly Skilled",
    "PEST": "Semi-Skilled",  "GEN":  "Semi-Skilled",
}
SERVICE_CERT = {
    "ELEC": "ITI/Electrical License",   "PLUM": "ITI/Plumbing License",
    "AC":   "ITI/Refrigeration Cert",   "APPL": "Basic Trade Cert",
    "CARP": "Basic Trade Cert",         "WELD": "ITI/Welding Cert",
    "TILE": "Basic Trade Cert",         "DRIV": "Valid Driving License",
    "DLVR": "None Required",            "ELEV": "Govt Elevator License",
    "PEST": "Govt Pest Control Cert",   "GEN":  "None Required",
}


# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — KEYWORD NLP EXTRACTOR  (replaces LLM / Ollama)
# Reads job title + description and maps phrases to U1-U6 codes
# ══════════════════════════════════════════════════════════════════════════════

# Each rule: (regex pattern, param_key, code_value)
EXTRACTION_RULES = [

    # ── U1_service ─────────────────────────────────────────────────────────
    # Broad patterns work on full text; title-priority logic handles conflicts.
    (r'electric(ian|al|ity|ity)?|wiring|rewir|switchboard|earthing|fuse.?box', "U1_service", "ELEC"),
    (r'plumb(er|ing|er)|pipe.?(repair|fit)|tap.?fix|toilet|drain|sewer|geyser', "U1_service", "PLUM"),
    (r'air.?condit|ac tech|hvac|split.?ac|window.?unit|refrig(erat|eration)',   "U1_service", "AC"),
    (r'appliance repair|washing.?machine|refrigerator|microwave|dishwasher',    "U1_service", "APPL"),
    (r'carpenter|carpentry|furniture|woodwork|cabinet|door.?frame',              "U1_service", "CARP"),
    (r'welder|welding|metal.?fab|fabricat|gate.?weld|grill.?weld',              "U1_service", "WELD"),
    (r'tile.?fix|tile.?lay|tiling|flooring|marble|granite|mosaic',              "U1_service", "TILE"),
    (r'\bdriver\b|driving|chauffeur|vehicle.?operator|cab.?driver',            "U1_service", "DRIV"),
    (r'delivery.?execut|delivery.?boy|delivery.?agent|courier|dispatch',         "U1_service", "DLVR"),
    (r'elevator|lift.?(techni|mechanic|repair|servic)',                          "U1_service", "ELEV"),
    (r'pest.?control|termite|fumigat|insect.?(control|treat)',                   "U1_service", "PEST"),

    # ── U1_complexity ──────────────────────────────────────────────────────
    (r'\bdiagnos|fault.?find|root.?cause|inspect|assess',       "U1_complexity", "DIA"),
    (r'\bcomplex|major.?fault|complete.?overhaul|rewir|renovation', "U1_complexity", "COM"),
    (r'\bmoderate|routine.?repair|standard\b',                  "U1_complexity", "MOD"),
    (r'\bsimple|minor|basic.?fix|small.?repair|quick.?fix\b',   "U1_complexity", "SIM"),

    # ── U1_equipment_age ───────────────────────────────────────────────────
    (r'\bvintage|antique|very.?old|classic.?model\b',           "U1_equipment_age", "VIN"),
    (r'\bold|aging|outdated|legacy|obsolete\b',                 "U1_equipment_age", "OLD"),
    (r'\bnew\b|latest.?model|recently.?install|brand.?new',     "U1_equipment_age", "NEW"),

    # ── U1_premises ────────────────────────────────────────────────────────
    (r'\bindustri|factory|warehouse|plant|manufact\b',          "U1_premises", "IND"),
    (r'\bcommercial|office|shop|mall|hotel|restaurant\b',       "U1_premises", "COM"),
    (r'\bresidenti|home|house|flat|apartment|villa\b',          "U1_premises", "RES"),

    # ── U1_safety ──────────────────────────────────────────────────────────
    (r'\blive.?wire|high.?voltage|hazardous|explosive|chemical.?leak\b', "U1_safety", "HIGH"),
    (r'\bheight|scaffold|ladder.?work|roof.?top\b',             "U1_safety", "MED"),
    (r'\blow.?risk|indoor|standard.?safety\b',                  "U1_safety", "LOW"),

    # ── U2_experience (from job description requirements) ─────────────────
    (r'\b15\+?\s*years?|master|principal.?tech|senior.?specialist\b',   "U2_experience", "MST"),
    (r'\b8|9|10|11|12|13|14\s*years?|expert|highly.?experi\b',         "U2_experience", "EXP"),
    (r'\b3|4|5|6|7\s*years?|experienc|intermediate\b',                  "U2_experience", "INT"),
    (r'\bfresher|0.?2.?year|entry.?level|no.?experience|beginner\b',    "U2_experience", "BEG"),

    # ── U2_certification ───────────────────────────────────────────────────
    (r'\bdegree|b\.?e\b|b\.?tech|diploma.?engineer\b',          "U2_certification", "DEG"),
    (r'\bgovt.?licen|government.?cert|licensed.?by|registered.?with\b', "U2_certification", "GOV"),
    (r'\biti|trade.?cert|vocational|certified\b',               "U2_certification", "BTC"),

    # ── U3_time (urgency) ──────────────────────────────────────────────────
    (r'\bimmediately|asap|right.?now|urgent(ly)?|emergency\b',  "U3_time", "NOW"),
    (r'\b2.?hour|within.?2.?hrs?|quick.?response\b',            "U3_time", "2H"),
    (r'\bsame.?day|today|this.?morning|this.?evening\b',        "U3_time", "SD"),
    (r'\bscheduled|this.?week|appointment|book.?in.?advance\b', "U3_time", "REG"),

    # ── U3_daytime ─────────────────────────────────────────────────────────
    (r'\bnight|midnight|11\s?pm|12\s?am|late.?night|after.?hours\b',   "U3_daytime", "NGT"),
    (r'\bevening|8\s?pm|9\s?pm|10\s?pm|after.?8\b',             "U3_daytime", "EVN"),

    # ── U3_holiday ─────────────────────────────────────────────────────────
    (r'\bpublic.?holiday|national.?holiday|diwali|dasara|ugadi|pongal|christmas\b', "U3_holiday", "PH"),
    (r'\bweekend|saturday|sunday\b',                            "U3_holiday", "WK"),

    # ── U4_distance ────────────────────────────────────────────────────────
    (r'\b30\+?\s*km|outstation|overnight|inter.?district\b',    "U4_distance", "EXD"),
    (r'\b15.?30\s*km|20\s*km|25\s*km|distant.?location\b',     "U4_distance", "DIS"),
    (r'\b5.?15\s*km|10\s*km|moderate.?distance\b',             "U4_distance", "MOD"),
    (r'\bnearby|local|within\s*5\s*km|proximal\b',              "U4_distance", "PRO"),

    # ── U4_vehicle ─────────────────────────────────────────────────────────
    (r'\bown.?car|own.?van|4.?wheel|four.?wheel\b',             "U4_vehicle", "4W"),
    (r'\bown.?bike|own.?scooter|two.?wheel|2.?wheel\b',         "U4_vehicle", "2W"),

    # ── U4_access ──────────────────────────────────────────────────────────
    (r'\bpaid.?parking|difficult.?access|narrow.?lane\b',       "U4_access", "PAID"),
    (r'\bhard.?to.?reach|limited.?access\b',                    "U4_access", "DIF"),

    # ── U5_tools ───────────────────────────────────────────────────────────
    (r'\bspecialised?.?tool|heavy.?equipment|custom.?tool\b',   "U5_tools", "SPC"),
    (r'\badvanced.?tool|power.?tool|drill|grinder\b',           "U5_tools", "ADV"),

    # ── U5_diagnostic ──────────────────────────────────────────────────────
    (r'\bthermal.?camera|thermograph|ir.?scan\b',               "U5_diagnostic", "TH"),
    (r'\bspecialised?.?diagnostic|oscilloscope|data.?logger\b', "U5_diagnostic", "SPC"),
    (r'\bmultimeter|voltmeter|clamp.?meter\b',                  "U5_diagnostic", "MM"),

    # ── U5_equipment ───────────────────────────────────────────────────────
    (r'\bscaffold\b',                                           "U5_equipment", "SCA"),
    (r'\bladder|step.?ladder|extension.?ladder\b',              "U5_equipment", "LAD"),
    (r'\bpower.?tool|angle.?grinder|electric.?drill\b',         "U5_equipment", "POW"),

    # ── U6_channel ─────────────────────────────────────────────────────────
    (r'\burbanclap|housejoy|just.?dial|sulekha|app.?booking|aggregator\b', "U6_channel", "APP"),
    (r'\bsociety.?contract|rwa|resident.?welfare|retainer\b',   "U6_channel", "SOC"),
    (r'\breferral|word.?of.?mouth|recommended.?by\b',           "U6_channel", "REF"),

    # ── U6_commission ──────────────────────────────────────────────────────
    (r'\b20\+?\s*%\s*commission|25\s*%\s*commission\b',         "U6_commission", "20+"),
    (r'\b15\s*%\s*commission\b',                                "U6_commission", "15"),
    (r'\b10\s*%\s*commission\b',                                "U6_commission", "10"),

    # ── U6_customer ────────────────────────────────────────────────────────
    (r'\bbuilder|developer|construction.?company|real.?estate\b', "U6_customer", "BLD"),
    (r'\bcorporate|company|business|organisation|enterprise\b', "U6_customer", "COR"),
]


# Explicit title → service mapping for the most common job titles.
# This is checked BEFORE regex in extract_params_from_text() so that
# a title like "Electrician" always wins even if description says "appliances".
TITLE_SERVICE_MAP = {
    "electrician":              "ELEC",
    "electrical technician":    "ELEC",
    "electrical engineer":      "ELEC",
    "plumber":                  "PLUM",
    "plumbing technician":      "PLUM",
    "ac technician":            "AC",
    "ac tech":                  "AC",
    "hvac technician":          "AC",
    "air conditioning":         "AC",
    "appliance repair":         "APPL",
    "appliance technician":     "APPL",
    "home appliance":           "APPL",
    "carpenter":                "CARP",
    "carpentry":                "CARP",
    "furniture":                "CARP",
    "welder":                   "WELD",
    "welding":                  "WELD",
    "tile fixer":               "TILE",
    "tiler":                    "TILE",
    "flooring":                 "TILE",
    "driver":                   "DRIV",
    "delivery executive":       "DLVR",
    "delivery boy":             "DLVR",
    "delivery agent":           "DLVR",
    "elevator technician":      "ELEV",
    "lift technician":          "ELEV",
    "pest control":             "PEST",
    "painter":                  "GEN",   # Painter is ambiguous — keep as GEN
}

# Compiled once for performance
COMPILED_RULES = [(re.compile(pat, re.IGNORECASE), key, val)
                  for pat, key, val in EXTRACTION_RULES]

# Default codes when no signal found
DEFAULTS = {
    "U1_service": "GEN",   "U1_complexity": "MOD",
    "U1_equipment_age": "MED", "U1_premises": "RES", "U1_safety": "LOW",
    "U2_experience": "INT", "U2_certification": "BTC",
    "U2_rating": "MED",    "U2_portfolio": "FEW",
    "U3_time": "REG",      "U3_daytime": "DAY", "U3_holiday": "N",
    "U4_distance": "PRO",  "U4_stay": "N",
    "U4_vehicle": "N",     "U4_access": "EASY",
    "U5_tools": "BAS",     "U5_diagnostic": "NON",
    "U5_consumables": "N", "U5_equipment": "NON",
    "U6_channel": "DIR",   "U6_commission": "N",
    "U6_customer": "IND",  "U6_repeat": "NEW",
}


def extract_params_from_text(title: str, description: str,
                              urgency_col: str = "REG") -> dict:
    """
    STEP 1: Rule-based NLP extraction.
    Scans title + description for keyword signals → returns U1-U6 codes.
    No API, no server, fully offline.

    Priority order (highest wins):
      1. Title-only match for U1_service  — title is authoritative for job type
      2. Full text (title + description) for all other params
      3. Urgency column override for U3_time
    """
    title_lower = title.lower().strip()
    desc_lower  = description.lower().strip()
    full_text   = f"{title_lower} {desc_lower}"

    params = dict(DEFAULTS)

    # ── Pass 1: scan full text for all non-service params ─────────────────
    for compiled_pat, key, val in COMPILED_RULES:
        if key != "U1_service" and compiled_pat.search(full_text):
            params[key] = val

    # ── Pass 2: U1_service — check explicit title map first, then regex ────
    # Strategy:
    #   a) Check TITLE_SERVICE_MAP with progressively shorter title substrings
    #   b) Fall back to regex on title only
    #   c) Fall back to regex on description
    #   d) Default to "GEN"
    # This ensures "Electrician" always → ELEC even if desc mentions "appliances".
    service_from_title = None
    service_from_desc  = None

    # (a) Explicit title lookup — try full title, then each leading word pair
    title_words = title_lower.strip()
    # Try longest match first
    for key_phrase, svc_code in TITLE_SERVICE_MAP.items():
        if key_phrase in title_words:
            service_from_title = svc_code
            break   # first (longest) match wins

    # (b) Regex on title if explicit map didn't match
    if not service_from_title:
        for compiled_pat, key, val in COMPILED_RULES:
            if key == "U1_service" and compiled_pat.search(title_lower):
                service_from_title = val

    # (c) Regex on description as fallback
    for compiled_pat, key, val in COMPILED_RULES:
        if key == "U1_service" and compiled_pat.search(desc_lower):
            service_from_desc = val

    # Title wins; fall back to description; then GEN
    if service_from_title:
        params["U1_service"] = service_from_title
    elif service_from_desc:
        params["U1_service"] = service_from_desc
    # else stays "GEN" from DEFAULTS

    # ── Pass 3: urgency column overrides U3_time when more specific ────────
    urgency_map = {
        "Today":     "SD",
        "Tommorow":  "SD",   # typo in source data — treat as same-day
        "Tomorrow":  "SD",
        "This Week": "REG",
    }
    if urgency_col in urgency_map:
        # Only override if text gave nothing better
        text_urgency = params["U3_time"]
        col_code     = urgency_map[urgency_col]
        # Urgency hierarchy: NOW > 2H > SD > REG
        priority = {"REG": 0, "SD": 1, "2H": 2, "NOW": 3}
        if priority.get(col_code, 0) > priority.get(text_urgency, 0):
            params["U3_time"] = col_code

    return params


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — WORKER PROFILE TEXT → SKILL TIER & PAY BANDS
# ══════════════════════════════════════════════════════════════════════════════

WORKER_PROFILE_RULES = [
    # Experience years
    (r'\b15\+?\s*years?|20\s*years?\b',                     "U2_experience", "MST"),
    (r'\b8|9|10|11|12|13|14\s*years?|highly.?experienc\b',  "U2_experience", "EXP"),
    (r'\b3|4|5|6|7\s*years?|experienced\b',                 "U2_experience", "INT"),
    (r'\bfresh|0.?2.?year|new.?to|no.?experienc\b',          "U2_experience", "BEG"),
    # Certification
    (r'\bgovt.?licen|government.?cert|licensed\b',           "U2_certification", "GOV"),
    (r'\biti|trade.?cert|vocational|certified\b',            "U2_certification", "BTC"),
    (r'\bdegree|b\.?e\b|b\.?tech\b',                        "U2_certification", "DEG"),
    # Rating
    (r'\b4\.8|4\.9|5\.0|top.?rated|excellent.?rating\b',    "U2_rating", "TOP"),
    (r'\b4\.3|4\.4|4\.5|4\.6|4\.7|highly.?rated\b',         "U2_rating", "HIGH"),
    (r'\b3\.5|3\.6|3\.7|3\.8|3\.9|4\.0|4\.1|4\.2\b',       "U2_rating", "MED"),
    # Vehicle
    (r'\bown.?car|own.?van|has.?vehicle|4.?wheel\b',         "U4_vehicle", "4W"),
    (r'\bown.?bike|own.?scooter|has.?bike|2.?wheel\b',       "U4_vehicle", "2W"),
    # Fast worker
    (r'\bfast.?worker|quick|efficient|high.?productivity\b', "U2_portfolio", "MANY"),
]

COMPILED_WORKER_RULES = [(re.compile(pat, re.IGNORECASE), key, val)
                          for pat, key, val in WORKER_PROFILE_RULES]


def extract_worker_profile(worker_notes: str) -> dict:
    """
    STEP 2: Scan worker free-text notes → update U2/U4 codes.
    Used to match workers to appropriate pay bands.
    """
    if not worker_notes or str(worker_notes).strip() in ("", "nan", "{}"):
        return {}
    overrides = {}
    text = str(worker_notes).lower()
    for compiled_pat, key, val in COMPILED_WORKER_RULES:
        if compiled_pat.search(text):
            overrides[key] = val
    return overrides


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — MARKET SIGNALS DETECTION
# ══════════════════════════════════════════════════════════════════════════════

DEMAND_SPIKE_SIGNALS = [
    r'\bshortage|high.?demand|in.?demand|scarce|hard.?to.?find\b',
    r'\bdiwali|dasara|ugadi|pongal|christmas|summer.?rush|monsoon\b',
    r'\bpeak.?season|festiv(al)?|holiday.?period\b',
    r'\burgent.?hiring|immediate.?require|critical.?vacancy\b',
]
COMPILED_DEMAND = [re.compile(p, re.IGNORECASE) for p in DEMAND_SPIKE_SIGNALS]

DEMAND_MULTIPLIER = 1.10   # +10% when market demand spike detected


def detect_market_signals(title: str, description: str) -> tuple:
    """
    STEP 3: Detect demand spikes or shortages in job posting text.
    Returns (demand_spike_detected: bool, multiplier: float, label: str)
    """
    text = f"{title} {description}"
    for pat in COMPILED_DEMAND:
        if pat.search(text):
            return True, DEMAND_MULTIPLIER, "market demand spike (+10%)"
    return False, 1.0, ""


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4 — FAIR WAGE COMPUTATION
# ══════════════════════════════════════════════════════════════════════════════

def compute_fair_wage(base_wage: float, params: dict,
                      market_mult: float = 1.0) -> tuple:
    """
    Apply all U1-U6 multipliers + flat add-ons to base_wage.
    Returns (fair_wage, total_multiplier, breakdown_dict, welfare_rate)
    """
    mult   = 1.0
    labels = []   # human-readable factor list

    for param_key, table in MULTIPLIERS.items():
        code = params.get(param_key, "")
        if code in table:
            m, label = table[code]
            if m != 1.0 and label:
                mult *= m
                labels.append(label)
            elif m != 1.0:
                mult *= m

    # Market demand signal
    if market_mult != 1.0:
        mult *= market_mult

    fair = base_wage * mult

    # Flat travel add-ons
    travel_add  = FLAT_ADDONS["U4_distance"].get(params.get("U4_distance", "PRO"), 0)
    vehicle_add = FLAT_ADDONS["U4_vehicle"].get(params.get("U4_vehicle", "N"), 0)
    if travel_add:
        fair += travel_add
        labels.append(FLAT_ADDON_LABELS.get(params["U4_distance"], f"travel +₹{travel_add}"))
    if vehicle_add:
        fair += vehicle_add
        labels.append(FLAT_ADDON_LABELS.get(params["U4_vehicle"], f"vehicle +₹{vehicle_add}"))

    # Commission deduction
    comm_pct = COMMISSION_PCT.get(str(params.get("U6_commission", "N")), 0)
    if comm_pct:
        ded = fair * (comm_pct / 100)
        fair -= ded
        labels.append(f"{comm_pct}% platform commission deducted")

    welfare_rate = next(r for t, r in WELFARE_TIERS if fair <= t)

    return round(fair, 2), round(mult, 4), labels, welfare_rate


# ══════════════════════════════════════════════════════════════════════════════
# STEP 5 — HUMAN-READABLE WAGE EXPLANATION  (satisfies REQ 2)
# ══════════════════════════════════════════════════════════════════════════════

def explain_wage_urban(fair_wage: float, base_wage: float,
                       labels: list, payment_unit: str,
                       service_code: str = "GEN") -> str:
    """
    STEP 5: Generate a plain-language explanation of the computed wage.

    Example output:
      "The suggested wage of ₹1,150/job is based on: complex fault (+30%),
       night-shift timing (+50%), and govt-licensed technician (+20%).
       Base rate was ₹600/job."

    This satisfies the Phase 5 requirement for algorithmic transparency
    as specified in requirements.md §15 and the Karnataka Gig Workers Act 2024.
    """
    unit = payment_unit.replace("per ", "").replace("_", " ") if payment_unit else "job"

    if not labels:
        return (f"The suggested wage of ₹{fair_wage:.2f}/{unit} is based on "
                f"standard rates for this service type. "
                f"Base rate was ₹{base_wage:.2f}/{unit}.")

    if len(labels) == 1:
        factors = labels[0]
    elif len(labels) == 2:
        factors = f"{labels[0]} and {labels[1]}"
    else:
        factors = ", ".join(labels[:-1]) + f", and {labels[-1]}"

    service_names = {
        "ELEC": "electrical work", "PLUM": "plumbing", "AC": "AC/HVAC service",
        "APPL": "appliance repair", "CARP": "carpentry", "WELD": "welding",
        "TILE": "tiling", "DRIV": "driving", "DLVR": "delivery",
        "ELEV": "elevator service", "PEST": "pest control", "GEN": "this service",
    }
    svc_name = service_names.get(service_code, "this service")

    return (
        f"The suggested wage of ₹{fair_wage:.2f}/{unit} for {svc_name} is based on: "
        f"{factors}. Base rate was ₹{base_wage:.2f}/{unit}."
    )


# ══════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

PARAM_COLS = [
    "U1_service", "U1_complexity", "U1_equipment_age", "U1_premises", "U1_safety",
    "U2_experience", "U2_certification", "U2_rating", "U2_portfolio",
    "U3_time", "U3_daytime", "U3_holiday",
    "U4_distance", "U4_stay", "U4_vehicle", "U4_access",
    "U5_tools", "U5_diagnostic", "U5_consumables", "U5_equipment",
    "U6_channel", "U6_commission", "U6_customer", "U6_repeat",
]


def execute_phase5(jobs_path: str, output_path: str,
                   worker_profiles_path: str = None,
                   max_rows: int = None):
    """
    Phase 5 main pipeline — no API, no Ollama required.

    For each job row:
      Step 1 — NLP keyword scan of title + description → 24 U1-U6 codes
      Step 2 — Worker profile text → updates experience/cert/vehicle codes
      Step 3 — Market signal detection → demand spike multiplier
      Step 4 — Multiplier math → computed_fair_wage
      Step 5 — Legal floor clamp
      Step 6 — Gap analysis
      Step 7 — explain_wage_urban() → human-readable explanation sentence
    """
    print(f"\n{'='*60}")
    print("Phase 5 — Urban Job Description AI Processing (Offline NLP)")
    print(f"{'='*60}")
    print(f"Input : {jobs_path}")
    print(f"Output: {output_path}")
    print("Mode  : Rule-based NLP (no API / no Ollama required)\n")

    # ── Load jobs ──────────────────────────────────────────────────────────
    df = pd.read_csv(jobs_path)

    # Drop old Phase 5 output columns if re-running (idempotent)
    old = PARAM_COLS + [
        "inferred_skill_tier", "inferred_cert_required",
        "computed_fair_wage", "total_multiplier", "multiplier_breakdown",
        "wage_gap_pct", "offered_vs_fair", "was_clamped",
        "welfare_fund_rate", "welfare_fund_contribution",
        "market_signal_detected", "wage_explanation",
    ]
    df.drop(columns=[c for c in old if c in df.columns], inplace=True)

    if max_rows:
        df = df.head(max_rows).copy()
        print(f"Demo mode: {max_rows} rows\n")

    # ── Load worker profiles (optional) ───────────────────────────────────
    worker_profile_map = {}
    if worker_profiles_path and os.path.exists(worker_profiles_path):
        wdf = pd.read_csv(worker_profiles_path)
        # Look for any text column: 'notes', 'profile_text', 'description'
        text_col = next(
            (c for c in ["notes", "profile_text", "description", "bio"]
             if c in wdf.columns), None
        )
        id_col = next(
            (c for c in ["worker_id", "id"] if c in wdf.columns), None
        )
        if text_col and id_col:
            worker_profile_map = dict(
                zip(wdf[id_col].astype(str), wdf[text_col].astype(str))
            )
            print(f"Loaded {len(worker_profile_map)} worker profiles from {worker_profiles_path}\n")

    # ── Output buffers ─────────────────────────────────────────────────────
    out = {col: [] for col in PARAM_COLS}
    out.update({
        "inferred_skill_tier":       [],
        "inferred_cert_required":    [],
        "computed_fair_wage":        [],
        "total_multiplier":          [],
        "multiplier_breakdown":      [],
        "wage_gap_pct":              [],
        "offered_vs_fair":           [],
        "was_clamped":               [],
        "welfare_fund_rate":         [],
        "welfare_fund_contribution": [],
        "market_signal_detected":    [],
        "wage_explanation":          [],   # ← REQ 2: human-readable sentence
    })

    total = len(df)
    demand_count = 0

    for idx, row in df.iterrows():
        title       = str(row.get("title",       ""))
        desc        = str(row.get("description", ""))
        urgency     = str(row.get("urgency",     "REG"))
        offered_min = float(row.get("offered_wage_min", 500))
        offered_max = float(row.get("offered_wage_max", 500))
        worker_id   = str(row.get("target_worker_id",
                                   row.get("worker_id", "")))
        payment_unit = str(row.get("payment_unit", "per job"))

        print(f"  [{idx+1:>4}/{total}] {title[:50]}", end="\r", flush=True)

        # ── Step 1: NLP extraction from job description ────────────────────
        params = extract_params_from_text(title, desc, urgency)

        # ── Step 2: Worker profile text → override U2/U4 codes ────────────
        worker_notes = worker_profile_map.get(worker_id, "")
        profile_overrides = extract_worker_profile(worker_notes)
        params.update(profile_overrides)

        # ── Step 3: Market signal detection ───────────────────────────────
        spike_detected, market_mult, market_label = detect_market_signals(title, desc)
        if spike_detected:
            demand_count += 1

        # ── Step 4: Compute fair wage ──────────────────────────────────────
        fair_wage, total_mult, labels, welfare_rate = compute_fair_wage(
            offered_min, params, market_mult
        )
        if spike_detected and market_label:
            labels = [market_label] + labels

        # ── Step 5: Legal floor clamp ──────────────────────────────────────
        was_clamped = False
        if fair_wage < URBAN_MIN_WAGE:
            fair_wage   = URBAN_MIN_WAGE
            was_clamped = True
            labels.append(f"clamped to Karnataka minimum ₹{URBAN_MIN_WAGE}")

        # ── Step 6: Gap analysis ───────────────────────────────────────────
        if offered_max > 0:
            gap_pct = round((fair_wage - offered_max) / offered_max * 100, 1)
            verdict = ("underpaying" if gap_pct > 5
                       else "overpaying" if gap_pct < -5
                       else "aligned")
        else:
            gap_pct, verdict = 0.0, "unknown"

        welfare_contrib = round(fair_wage * welfare_rate, 2)

        # ── Step 7: Human-readable explanation (REQ 2) ────────────────────
        explanation = explain_wage_urban(
            fair_wage, offered_min, labels,
            payment_unit, params.get("U1_service", "GEN")
        )

        # ── Inferred fields ────────────────────────────────────────────────
        svc        = params.get("U1_service", "GEN")
        skill_tier = SERVICE_SKILL.get(svc, "Semi-Skilled")
        cert_req   = SERVICE_CERT.get(svc,  "Basic Trade Cert")

        # ── Store ──────────────────────────────────────────────────────────
        for col in PARAM_COLS:
            out[col].append(params.get(col, DEFAULTS.get(col, "")))

        out["inferred_skill_tier"].append(skill_tier)
        out["inferred_cert_required"].append(cert_req)
        out["computed_fair_wage"].append(fair_wage)
        out["total_multiplier"].append(total_mult)
        out["multiplier_breakdown"].append(json.dumps(labels))
        out["wage_gap_pct"].append(gap_pct)
        out["offered_vs_fair"].append(verdict)
        out["was_clamped"].append(was_clamped)
        out["welfare_fund_rate"].append(welfare_rate)
        out["welfare_fund_contribution"].append(welfare_contrib)
        out["market_signal_detected"].append(spike_detected)
        out["wage_explanation"].append(explanation)

    # ── Write output ───────────────────────────────────────────────────────
    print()   # clear \r line
    for col, vals in out.items():
        df[col] = vals

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    df.to_csv(output_path, index=False)

    # ── Summary ────────────────────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print(f"Phase 5 complete.  {total} rows processed.")
    print(f"  Demand spikes detected : {demand_count}")
    print(f"  Rows clamped           : {sum(out['was_clamped'])}")
    print(f"  Mean fair wage         : ₹{sum(out['computed_fair_wage'])/total:.2f}")
    print(f"  Mean multiplier        : {sum(out['total_multiplier'])/total:.2f}×")
    print()
    print("  Offered vs Fair:")
    for v in ["underpaying", "aligned", "overpaying", "unknown"]:
        n = out["offered_vs_fair"].count(v)
        print(f"    {v:<12} : {n:>5}  ({n/total*100:.1f}%)")
    print()
    print("  Top service types extracted:")
    from collections import Counter
    for svc, n in Counter(out["U1_service"]).most_common(6):
        print(f"    {svc:<6} : {n}")
    print()
    print("  Sample wage explanation (row 1):")
    print(f"    {out['wage_explanation'][0]}")
    print()
    print(f"  Output: {output_path}")
    print(f"  New columns added: {len(out)}")
    print(f"{'─'*60}\n")


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Phase 5: Process urban job descriptions — offline NLP, no API needed"
    )
    parser.add_argument("--input",
        default="data/processed_data/jobs_final.csv")
    parser.add_argument("--output",
        default="outputs/jobs_phase5_enriched.csv")
    parser.add_argument("--workers",
        default=None,
        help="Optional: path to workers CSV with free-text notes column")
    parser.add_argument("--max-rows", type=int, default=None)
    args = parser.parse_args()

    execute_phase5(
        jobs_path=args.input,
        output_path=args.output,
        worker_profiles_path=args.workers,
        max_rows=args.max_rows,
    )
