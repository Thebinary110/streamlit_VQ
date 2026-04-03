import streamlit as st
import pandas as pd
import os

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="VQA Annotator",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  QUESTIONS & ENCODINGS
# ─────────────────────────────────────────────
QUESTIONS = [
    {"id": "Q1.a",  "section": "A) Weather",                           "text": "What was the time of day during the incident?",                                             "options": {"Day": 0, "Dawn (Sunrise)": 1, "Dusk (Sunset)": 2, "Night": 3, "Unknown": -1}},
    {"id": "Q1.b",  "section": "A) Weather",                           "text": "What were the weather conditions during the incident?",                                     "options": {"Sunny / Clear": 0, "Cloudy": 1, "Rainy": 2, "Partly Cloudy": 3, "Snowy": 4, "Foggy": 5, "Unknown": -1}},
    {"id": "Q2",    "section": "B) Light Condition",                    "text": "What was the lighting condition at the time of the incident?",                             "options": {"Daylight": 0, "Headlights Only": 1, "Sunrise / Sunset – Early morning low-light": 2, "Streetlights On": 4, "Unknown": -1}},
    {"id": "Q3.a",  "section": "C) Traffic Environment",                "text": "Where did the incident take place (traffic environment)?",                                 "options": {"Urban Area – City streets with dense buildings, intersections, and traffic": 0, "Suburban Area – Residential or mixed-use commercial/residential area": 2, "Rural Area – Open or undeveloped roadside with sparse traffic": 3, "Unknown": -1}},
    {"id": "Q3.b",  "section": "C) Traffic Environment",                "text": "What facilities were present in the surrounding environment?",                             "options": {"Urban Area – Skyscrapers, businesses, etc.": 1, "Construction Zone / Work Area – Road partially blocked or altered": 2, "Residential Area": 3, "Parking Lot / Gas Station – Off-road traffic environment": 4, "Near a School / College – Educational zone with pedestrian activity": 5, "Unknown": -1}},
    {"id": "Q4.a",  "section": "D) Road Configuration",                 "text": "What is the road configuration at the incident time?",                                    "options": {"Highway": 1, "Intersection": 2, "T-Junction / Y-Junction": 3, "Residential Street": 4, "Bridge / Overpass / Underpass": 5, "Roundabout / Traffic Circle": 6, "Exit / Entrance Ramp": 7, "Unknown": -1}},
    {"id": "Q4.b",  "section": "D) Road Configuration",                 "text": "Road lane configuration?",                                                                "options": {"Two-Way Divided": 0, "Two-Way Not Divided": 1, "One-Way": 2, "Unknown": -1}},
    {"id": "Q4.c",  "section": "D) Road Configuration",                 "text": "Lane direction of Ego-Car at time of incident?",                                          "options": {"Right": 0, "Left": 1, "Middle": 2, "Unknown": -1}},
    {"id": "Q5.a",  "section": "E) Incident Type",                      "text": "What is the category of the incident?",                                                    "options": {"Pedestrian / Cyclist / Vulnerable Road Users": 0, "Vehicle-to-Vehicle": 1, "Animals / Objects": 2, "No Collision": 3, "Barriers / Fixed Objects": 5, "Vehicle Loss of Control / Rollover": 6, "Unknown": -1}},
    {"id": "Q5.b",  "section": "E) Incident Type",                      "text": "Primary Incident Entity – Who caused or could have prevented the incident?",              "options": {"Pedestrian": 0, "Ego-Car": 1, "Animal": 2, "No Collision": 3, "Another Vehicle": 5, "Cyclist": 6, "Flying Object": 10, "Smoke": 13, "Object on the Road": 29, "Unknown": -1}},
    {"id": "Q5.c",  "section": "E) Incident Type",                      "text": "If Primary Incident Entity is a vehicle, what type of vehicle is it?",                    "options": {"Small Car": 0, "No Collision": 1, "Truck": 2, "Bicycle": 3, "Bicycle Cart": 4, "Motorcycle": 5, "Scooter": 6, "SUV": 8, "Bus": 9, "Unknown": -1}},
    {"id": "Q5.e",  "section": "E) Incident Type",                      "text": "Primary Entity Behavior?",                                                                "options": {"Crossing": 0, "Speeding": 1, "Driving Normally": 3, "Overtaking / Changing Lanes": 4, "Turning": 6, "Walking": 7, "Stopped": 8, "Swerving": 10, "Ignoring Traffic Signal": 11, "Lost Control": 12, "Fell Down": 13, "Rolling Through": 14, "Failure to Yield": 15, "Flying": 16, "Rolling Over": 17, "Stationary": 18, "Fallen into the Road": 19, "Unknown": -1}},
    {"id": "Q5.f",  "section": "E) Incident Type",                      "text": "Secondary Incident Entity – Victim, secondary cause or entity that was hit?",            "options": {"Cyclist": 0, "Ego-Car": 1, "Another Vehicle": 2, "Object or Barrier": 3, "Pedestrian": 4, "Scooter": 5, "Animal": 6, "Unknown": -1}},
    {"id": "Q5.g",  "section": "E) Incident Type",                      "text": "If Secondary Incident Entity is a vehicle, what type of vehicle is it?",                  "options": {"Scooter": 0, "Small Car": 1, "Bicycle": 2, "Truck": 3, "SUV": 4, "Bus": 5, "Unknown": -1}},
    {"id": "Q5.i",  "section": "E) Incident Type",                      "text": "Secondary Entity Behavior?",                                                              "options": {"Driving Normally": 0, "Swerving": 1, "Fixed Position (also for stationary cars)": 2, "Speeding": 3, "Crossing": 4, "Turning": 5, "Lost Control": 6, "Failure to Yield": 7, "Flying": 8, "Stopped": 9, "Fallen onto Road": 10, "Overtaking / Changing Lanes": 11, "Rolling Over": 13, "U-Turn": 14, "Unknown": -1}},
    {"id": "Q5.j",  "section": "E) Incident Type",                      "text": "Incident peak?",                                                                          "options": {"Near-Miss": 0, "No Collision": 1, "Collision": 2, "No Effect": 3, "Avoided in Advance": 4, "Chain-Reaction": 5, "Unknown": -1}},
    {"id": "Q6.a",  "section": "F) Incident Prevention Measure",        "text": "How could this incident most likely have been prevented by the Primary Entity?",          "options": {"Primary Entity was traveling unsafe": 0, "No Fault: Primary Entity was behaving normally but could not prevent incident": 1, "Primary Entity could have maneuvered but did not": 2, "No Incident": 3, "No Fault: Primary Entity avoided incident": 4, "Primary Entity is not capable of preventing accident (animal/inanimate)": 5, "Primary Entity had defect (object/part fell off, equipment failure)": 6, "Unknown": -1}},
    {"id": "Q6.b",  "section": "F) Incident Prevention Measure",        "text": "How could this incident most likely have been prevented by the Secondary Entity?",        "options": {"No Fault: Secondary Entity avoided incident": 0, "No Fault: Secondary Entity was behaving normally but could not prevent accident": 1, "Secondary Entity is not capable of preventing accident (animal/inanimate)": 2, "Secondary Entity was traveling unsafe": 3, "No Incident": 4, "Secondary Entity had defect (object/part fell off, equipment failure)": 5, "Secondary Entity could have maneuvered but did not": 6, "Unknown": -1}},
    {"id": "Q7.a",  "section": "G) Initial Point of Impact",            "text": "If the Primary Entity was a vehicle, where on the vehicle did the initial impact occur?", "options": {"No Collision": 0, "Front": 1, "Left Side": 2, "Right Side": 4, "Rear": 5, "Top / Roof": 6, "Unknown": -1}},
    {"id": "Q7.b",  "section": "G) Initial Point of Impact",            "text": "If the Primary Entity was a vehicle, what side of the impacted area was hit?",            "options": {"No Collision": 0, "Left Corner": 2, "Front": 3, "Right Side of Vehicle": 4, "Right Corner": 5, "Undercarriage / Bottom": 6, "Left Side of Vehicle": 7, "Unknown": -1}},
    {"id": "Q7.c",  "section": "G) Initial Point of Impact",            "text": "If the Secondary Entity was a vehicle, where on the vehicle did the initial impact occur?","options": {"No Collision": 0, "Right Side": 1, "Front": 2, "Top / Roof": 3, "Left Side": 5, "Rear": 6, "Unknown": -1}},
    {"id": "Q7.d",  "section": "G) Initial Point of Impact",            "text": "If the Secondary Entity was a vehicle, what side of the impacted area was hit?",          "options": {"No Collision": 0, "Left Corner": 1, "Right Corner": 3, "Left Side of the Vehicle": 4, "Roof / Top": 5, "Right Side of Vehicle": 6, "Front Grill / Bumper": 7, "Mid-Right Side": 9, "Mid-Left Side of Truck": 10, "Undercarriage / Bottom": 11, "Rear": 12, "Unknown": -1}},
    {"id": "Q8",    "section": "H) Traffic Control & Signage Presence", "text": "What traffic control or road sign is present at the incident location?",                  "options": {"Yield / Give Way Sign": 0, "None Visible": 1, "Traffic Light": 3, "Construction / Work Zone Sign": 4, "No Entry / One-Way Sign": 5, "Pedestrian Crossing": 6, "Traffic Light Ahead Sign": 7, "School Zone / Warning Sign": 8, "Speed Limit Sign": 9, "Stop Sign": 10, "Railroad Crossing Sign / Gate": 11, "Unknown": -1}},
    {"id": "Q9.a",  "section": "I) Road Surface & Material Condition",  "text": "What was the road surface condition during the incident?",                                "options": {"Dry Pavement": 0, "Wet Road": 1, "Snow / Ice Covered": 2, "Debris / Mud on Road": 3, "Unknown": -1}},
    {"id": "Q9.b",  "section": "I) Road Surface & Material Condition",  "text": "What type of road material is the vehicle driving on?",                                   "options": {"Asphalt / Blacktop": 0, "Concrete": 1, "Gravel / Dirt": 3, "Unknown": -1}},
]

NUM_Q        = len(QUESTIONS)
CSV_PATH     = "annotations.csv"
LOCK_PATH    = "ownership.csv"   # tracks who answered what

# ─────────────────────────────────────────────
#  ANNOTATIONS CSV
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def _read_csv(path: str, _mtime: float) -> pd.DataFrame:
    return pd.read_csv(path)

def load_csv() -> pd.DataFrame:
    if not os.path.exists(CSV_PATH):
        rows = [{"video_id": vid, **{q["id"]: -1 for q in QUESTIONS}} for vid in range(661)]
        pd.DataFrame(rows).to_csv(CSV_PATH, index=False)
    return _read_csv(CSV_PATH, os.path.getmtime(CSV_PATH))

def save_csv(df: pd.DataFrame):
    df.to_csv(CSV_PATH, index=False)
    _read_csv.clear()

def get_val(df: pd.DataFrame, vid: int, qid: str) -> int:
    row = df[df["video_id"].astype(int) == int(vid)]
    return int(row.iloc[0][qid]) if not row.empty else -1

def set_val(df: pd.DataFrame, vid: int, qid: str, val: int) -> pd.DataFrame:
    df["video_id"] = df["video_id"].astype(int)
    matches = df.index[df["video_id"] == int(vid)]
    if len(matches) == 0:
        new_row = {"video_id": int(vid), **{q["id"]: -1 for q in QUESTIONS}}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        matches = df.index[df["video_id"] == int(vid)]
    df.at[matches[0], qid] = val
    return df

def answered_count(df: pd.DataFrame, vid: int) -> int:
    row = df[df["video_id"].astype(int) == int(vid)]
    if row.empty:
        return 0
    return sum(1 for q in QUESTIONS if int(row.iloc[0][q["id"]]) != -1)

def label_from_val(q: dict, val: int) -> str:
    for lbl, v in q["options"].items():
        if v == val:
            return lbl
    return "Unknown"

# ─────────────────────────────────────────────
#  OWNERSHIP / LOCK CSV
#  columns: video_id | q_id | answered_by
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def _read_lock(path: str, _mtime: float) -> pd.DataFrame:
    return pd.read_csv(path)

def load_lock() -> pd.DataFrame:
    if not os.path.exists(LOCK_PATH):
        pd.DataFrame(columns=["video_id", "q_id", "answered_by"]).to_csv(LOCK_PATH, index=False)
    return _read_lock(LOCK_PATH, os.path.getmtime(LOCK_PATH))

def save_lock(ldf: pd.DataFrame):
    ldf.to_csv(LOCK_PATH, index=False)
    _read_lock.clear()

def get_owner(ldf: pd.DataFrame, vid: int, qid: str) -> str:
    """Returns username who answered this cell, or '' if nobody has."""
    mask = (ldf["video_id"].astype(int) == int(vid)) & (ldf["q_id"] == qid)
    row  = ldf[mask]
    return str(row.iloc[0]["answered_by"]) if not row.empty else ""

def set_owner(ldf: pd.DataFrame, vid: int, qid: str, username: str) -> pd.DataFrame:
    mask = (ldf["video_id"].astype(int) == int(vid)) & (ldf["q_id"] == qid)
    if ldf[mask].empty:
        new_row = {"video_id": int(vid), "q_id": qid, "answered_by": username}
        ldf = pd.concat([ldf, pd.DataFrame([new_row])], ignore_index=True)
    else:
        ldf.loc[mask, "answered_by"] = username
    return ldf

def is_locked_for(ldf: pd.DataFrame, vid: int, qid: str, username: str) -> bool:
    """True if this cell is owned by someone OTHER than the current user."""
    owner = get_owner(ldf, vid, qid)
    return owner != "" and owner != username

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
def _init():
    for k, v in {
        "username":    "",
        "logged_in":   False,
        "video_id":    0,
        "q_idx":       0,
        "in_range":    False,
        "range_start": 0,
        "range_end":   660,
        "df":          None,
        "ldf":         None,
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()

if st.session_state.df  is None: st.session_state.df  = load_csv()
if st.session_state.ldf is None: st.session_state.ldf = load_lock()

df:  pd.DataFrame = st.session_state.df
ldf: pd.DataFrame = st.session_state.ldf

# ─────────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background:#0f1117; }
[data-testid="stSidebar"]          { background:#161b27; }
.q-card {
    background:#1a2332; border:2px solid #2d4a6b;
    border-radius:14px; padding:24px 28px 20px; margin-bottom:20px;
}
.q-card-locked {
    background:#1a1a2e; border:2px solid #6b2d2d;
    border-radius:14px; padding:24px 28px 20px; margin-bottom:20px;
}
.q-section { font-size:11px; font-weight:700; letter-spacing:1.5px;
             text-transform:uppercase; color:#63b3ed; margin-bottom:6px; }
.q-id      { font-size:13px; font-weight:700; color:#90cdf4; margin-bottom:6px; }
.q-text    { font-size:18px; font-weight:600; color:#e2e8f0;
             line-height:1.5; margin-bottom:14px; }
.badge-done   { background:#276749; color:#9ae6b4; border-radius:20px; padding:4px 14px; font-size:12px; font-weight:700; display:inline-block; }
.badge-skip   { background:#744210; color:#fbd38d; border-radius:20px; padding:4px 14px; font-size:12px; font-weight:700; display:inline-block; }
.badge-locked { background:#6b2d2d; color:#feb2b2; border-radius:20px; padding:4px 14px; font-size:12px; font-weight:700; display:inline-block; }
.qmap-wrap { display:flex; flex-wrap:wrap; gap:5px; margin-bottom:14px; }
.qm        { width:38px; height:38px; line-height:38px; text-align:center; border-radius:8px; font-size:12px; font-weight:700; }
.qm-done   { background:#276749; color:#9ae6b4; }
.qm-locked { background:#6b2d2d; color:#feb2b2; }
.qm-cur    { background:#2b6cb0; color:#bee3f8; border:2px solid #63b3ed; }
.qm-empty  { background:#2d3748; color:#718096; }
.login-box { background:#1a2332; border:2px solid #2d4a6b; border-radius:14px; padding:30px; max-width:400px; margin:80px auto; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  LOGIN GATE
# ─────────────────────────────────────────────
if not st.session_state.logged_in:
    st.markdown("""
    <div class="login-box">
        <h2 style="color:#e2e8f0; text-align:center; margin-bottom:6px;">VQA Annotator</h2>
        <p style="color:#a0aec0; text-align:center; margin-bottom:24px;">Enter your username to begin</p>
    </div>
    """, unsafe_allow_html=True)
    col_c = st.columns([1, 2, 1])[1]
    with col_c:
        uname = st.text_input("Username", placeholder="e.g. user_01", label_visibility="collapsed")
        if st.button("Enter", use_container_width=True, type="primary"):
            if uname.strip():
                st.session_state.username  = uname.strip()
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.warning("Please enter a username.")
    st.stop()

username = st.session_state.username

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## VQA Annotator")
    st.markdown(f"Logged in as **{username}**")
    if st.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username  = ""
        st.rerun()
    st.divider()

    st.markdown("### Select Video ID")
    vid_input = st.number_input("Video ID (0 – 660)", min_value=0, max_value=660,
                                value=st.session_state.video_id, step=1)
    if st.button("Load", use_container_width=True, type="primary"):
        st.session_state.video_id = int(vid_input)
        st.session_state.q_idx   = 0
        st.session_state.in_range = False
        st.rerun()

    st.divider()
    st.markdown("### Jump to Question")
    _safe_q = max(1, min(st.session_state.q_idx + 1, NUM_Q))
    jump = st.number_input("Question # (1–25)", min_value=1, max_value=NUM_Q,
                           value=_safe_q, step=1)
    if st.button("Go to Question", use_container_width=True):
        st.session_state.q_idx   = int(jump) - 1
        st.session_state.in_range = False
        st.rerun()

    st.divider()
    st.markdown("### Answer a Range of Videos")
    c1, c2 = st.columns(2)
    with c1: rs = st.number_input("From Video ID", min_value=0, max_value=660, value=0,   step=1)
    with c2: re = st.number_input("To Video ID",   min_value=0, max_value=660, value=660, step=1)
    if st.button("Start Range Mode", use_container_width=True):
        if int(rs) <= int(re):
            st.session_state.range_start = int(rs)
            st.session_state.range_end   = int(re)
            st.session_state.video_id    = int(rs)
            st.session_state.q_idx       = 0
            st.session_state.in_range    = True
            st.rerun()
        else:
            st.warning("'From' must be <= 'To'")
    if st.session_state.in_range:
        st.info(f"Range mode: Video {st.session_state.range_start} to {st.session_state.range_end}\nCurrent: Video {st.session_state.video_id}")
        if st.button("Exit Range Mode", use_container_width=True):
            st.session_state.in_range = False
            st.rerun()

    st.divider()
    done = answered_count(df, st.session_state.video_id)
    st.markdown(f"### Video {st.session_state.video_id} Progress")
    st.progress(done / NUM_Q)
    st.markdown(f"**{done} / {NUM_Q}** answered ({int(done/NUM_Q*100)}%)")

    st.divider()
    st.markdown("### Export")

    SUBMISSION_COLS = {
        "Q1.a": "A)Weather:\nQ1.a: What was the time of day during the incident?",
        "Q1.b": "A)Weather:\nQ1.b: What were the weather conditions during the incident?",
        "Q2":   "B) Light Condition:\nQ2: What was the lighting condition at the time of the incident?",
        "Q3.a": "C) Traffic Environment:\nQ3.a: Where did the incident take place (traffic environment)?",
        "Q3.b": "C) Traffic Environment:\nQ3.b: What facilities were present in the surrounding environment?",
        "Q4.a": "D) Road Configuration\nQ4.a: What is the road configuration at the incident time?",
        "Q4.b": "D) Road Configuration\nQ4.b: Road lane configuration:",
        "Q4.c": "D) Road Configuration\nQ4.c: Lane direction of Ego-Car at time of incident:",
        "Q5.a": "E) Incident Type\nQ5.a: What is the category of the incident?",
        "Q5.b": "E) Incident Type\nQ5.b: Primary Incident Entity (Who caused or could have prevented the incident)?",
        "Q5.c": "E) Incident Type\nQ5.c: If Primary Incident Entity is a vehicle, what type of vehicle is it?",
        "Q5.e": "E) Incident Type\nQ5.e: Primary Entity Behavior:",
        "Q5.f": "E) Incident Type\nQ5.f Secondary Incident Entity (Victim, secondary cause or entity that was hit):",
        "Q5.g": "E) Incident Type:\nQ5.g: If Secondary Incident Entity is a vehicle, what type of vehicle is it?",
        "Q5.i": "E) Incident Type\nQ5.i: Secondary Entity Behavior:",
        "Q5.j": "E) Incident Type\nQ5.j: Incident peak",
        "Q6.a": "F) Incident Prevention Measure\nQ6.a: How could this Incident most likely have been prevented by the Primary Entity?",
        "Q6.b": "F) Incident Prevention Measure\nQ6.b: How could this incident most likely have been prevented by the Secondary Entity?",
        "Q7.a": "G)Initial Point of Impact\nQ7.a: If the Primary Entity was a vehicle, where on the vehicle did the initial impact occur?",
        "Q7.b": "G)Initial Point of Impact\nQ7.b: If the Primary Entity was a vehicle, what side of the impacted area was hit?",
        "Q7.c": "G)Initial Point of Impact\nQ7.c: If the Secondary Entity was a vehicle, where on the vehicle did the initial impact occur?",
        "Q7.d": "G)Initial Point of Impact\nQ7.d: If the Secondary Entity was a vehicle, what side of the impacted area was hit?",
        "Q8":   "H) Traffic Control & Signage Presence:\nQ8: What traffic control or road sign is present at the incident location?",
        "Q9.a": "I) Road Surface & Material Condition\nQ9.a: What was the road surface condition during the incident?",
        "Q9.b": "I) Road Surface & Material Condition\nQ9.b: What type of road material is the vehicle driving on?",
    }

    def build_submission(src: pd.DataFrame) -> pd.DataFrame:
        src_indexed = src.set_index(src["video_id"].astype(int))
        rows = []
        for vid_id in range(661):
            r = {"video_id": vid_id}
            if vid_id in src_indexed.index:
                row = src_indexed.loc[vid_id]
                for qid, col_name in SUBMISSION_COLS.items():
                    val = row[qid]
                    r[col_name] = -1 if (pd.isna(val) or str(val).strip() == "") else int(val)
            else:
                for col_name in SUBMISSION_COLS.values():
                    r[col_name] = -1
            rows.append(r)
        return pd.DataFrame(rows)

    st.download_button("Download submission CSV",
                       data=build_submission(df).to_csv(index=False).encode(),
                       file_name="submission.csv", mime="text/csv",
                       use_container_width=True)

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
vid = st.session_state.video_id
q_i = st.session_state.q_idx
q   = QUESTIONS[q_i]
done = answered_count(df, vid)

# Header
h1, h2, h3, h4 = st.columns([3, 1, 1, 1])
with h1: st.markdown(f"## Video ID: `{vid}`")
with h2: st.metric("Answered", f"{done} / {NUM_Q}")
with h3: st.metric("Complete", f"{int(done/NUM_Q*100)}%")
with h4: st.markdown(f"<div style='padding-top:18px;color:#90cdf4;font-weight:600;'>User: {username}</div>", unsafe_allow_html=True)
st.progress(done / NUM_Q)
st.divider()

# Question map — show locked cells in red
map_html = '<div class="qmap-wrap">'
for i, qq in enumerate(QUESTIONS):
    v     = get_val(df, vid, qq["id"])
    owner = get_owner(ldf, vid, qq["id"])
    locked_for_me = is_locked_for(ldf, vid, qq["id"], username)
    if i == q_i:
        cls = "qm-cur"
    elif locked_for_me:
        cls = "qm-locked"
    elif v != -1:
        cls = "qm-done"
    else:
        cls = "qm-empty"
    qid = qq["id"]
    map_html += f'<div class="qm {cls}" title="{qid}">{i+1}</div>'
map_html += "</div>"
st.markdown(map_html, unsafe_allow_html=True)
st.caption("Blue = Current   Green = Answered by you   Red = Locked by another user   Grey = Unanswered")

# Nav arrows
n1, n2, n3 = st.columns([1, 3, 1])
with n1:
    if st.button("Prev", use_container_width=True, disabled=(q_i == 0)):
        st.session_state.q_idx = q_i - 1
        st.rerun()
with n2:
    st.markdown(f"<div style='text-align:center;color:#90cdf4;font-weight:700;"
                f"font-size:15px;padding-top:6px;'>Question {q_i+1} of {NUM_Q}</div>",
                unsafe_allow_html=True)
with n3:
    if st.button("Next", use_container_width=True, disabled=(q_i == NUM_Q - 1)):
        st.session_state.q_idx = q_i + 1
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# Check lock status for current question
cur_val      = get_val(df, vid, q["id"])
cur_label    = label_from_val(q, cur_val) if cur_val != -1 else None
owner        = get_owner(ldf, vid, q["id"])
locked_for_me = is_locked_for(ldf, vid, q["id"], username)

# Question card
if locked_for_me:
    badge     = f'<span class="badge-locked">Locked — answered by {owner}</span>'
    card_cls  = "q-card-locked"
elif cur_val != -1:
    badge     = f'<span class="badge-done">Answered: {cur_label} (encoded: {cur_val})</span>'
    card_cls  = "q-card"
else:
    badge     = '<span class="badge-skip">Not yet answered</span>'
    card_cls  = "q-card"

st.markdown(f"""
<div class="{card_cls}">
  <div class="q-section">{q['section']}</div>
  <div class="q-id">{q['id']}   Question {q_i+1} of {NUM_Q}</div>
  <div class="q-text">{q['text']}</div>
  {badge}
</div>
""", unsafe_allow_html=True)

# Radio MCQ — disabled if locked
opts        = list(q["options"].keys())
radio_index = opts.index(cur_label) if cur_label in opts else None

if locked_for_me:
    st.error(f"This question was already answered by **{owner}**. You cannot change it.")
    st.radio("Answer (read-only):", options=opts, index=radio_index,
             key=f"r_{vid}_{q_i}", disabled=True)
    if st.button("Next question", use_container_width=True):
        if q_i < NUM_Q - 1:
            st.session_state.q_idx = q_i + 1
            st.rerun()
else:
    selection = st.radio("Choose your answer:", options=opts,
                         index=radio_index, key=f"r_{vid}_{q_i}")

    if st.button("Confirm & Next" if q_i < NUM_Q - 1 else "Confirm & Save",
                 use_container_width=True, type="primary",
                 disabled=(selection is None or selection == cur_label)):
        val = q["options"][selection]
        # save answer
        df  = set_val(df, vid, q["id"], val)
        st.session_state.df = df
        save_csv(df)
        # record ownership
        ldf = set_owner(ldf, vid, q["id"], username)
        st.session_state.ldf = ldf
        save_lock(ldf)
        # auto-advance
        if q_i < NUM_Q - 1:
            st.session_state.q_idx = q_i + 1
        else:
            if st.session_state.in_range:
                nxt_vid = vid + 1
                if nxt_vid <= st.session_state.range_end:
                    st.session_state.video_id = nxt_vid
                    st.session_state.q_idx    = 0
                else:
                    st.session_state.in_range = False
        st.rerun()

st.divider()

# Next unanswered (skip locked ones too)
unanswered = [
    i for i, qq in enumerate(QUESTIONS)
    if get_val(df, vid, qq["id"]) == -1 and not is_locked_for(ldf, vid, qq["id"], username)
]
if unanswered:
    ua1, ua2 = st.columns([3, 1])
    with ua1:
        st.markdown(f"**{len(unanswered)} question(s) available to answer.**  "
                    f"Next: Q{unanswered[0]+1} – *{QUESTIONS[unanswered[0]]['id']}*")
    with ua2:
        if st.button("Skip to Next Unanswered", use_container_width=True):
            st.session_state.q_idx   = unanswered[0]
            st.session_state.in_range = False
            st.rerun()
else:
    all_done = all(get_val(df, vid, qq["id"]) != -1 for qq in QUESTIONS)
    if all_done:
        st.success(f"All {NUM_Q} questions answered for Video {vid}!")
    else:
        st.warning("Remaining questions are locked by other users.")

# Summary expander
with st.expander("View all answers for this video", expanded=False):
    rows = []
    for i, qq in enumerate(QUESTIONS):
        v   = get_val(df, vid, qq["id"])
        own = get_owner(ldf, vid, qq["id"])
        rows.append({
            "#":         i + 1,
            "Q ID":      qq["id"],
            "Section":   qq["section"],
            "Question":  qq["text"],
            "Answer":    label_from_val(qq, v) if v != -1 else "—",
            "Encoded":   int(v) if v != -1 else "",
            "Answered by": own if own else "—",
            "Status":    "Locked" if (own and own != username) else ("Done" if v != -1 else "Pending"),
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)