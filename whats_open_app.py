import streamlit as st
from datetime import datetime, time
import re

st.set_page_config(page_title="What’s Open Right Now — Hyatt Vivid PDC", page_icon="⏰", layout="centered")

# === Hard-coded schedule data (extracted from your Excel) ===
SCHEDULE = [
  {
    "category": "Food",
    "name": "BAREFOOT",
    "kind": "HEALTHY",
    "hours": {
      "Monday": "8A-6P",
      "Tuesday": "8A-6P",
      "Wednesday": "8A-6P",
      "Thursday": "8A-6P",
      "Friday": "8A-6P",
      "Saturday": "8A-6P",
      "Sunday": "8A-6P"
    }
  },
  {
    "category": "Food",
    "name": "MEXICAN RINCON",
    "kind": "MEXICAN",
    "hours": {
      "Monday": "12P-5P",
      "Tuesday": "12P-5P",
      "Wednesday": "12P-5P",
      "Thursday": "12P-5P",
      "Friday": "12P-5P",
      "Saturday": "12P-5P",
      "Sunday": "12P-5P"
    }
  },
  {
    "category": "Food",
    "name": "SPICE",
    "kind": "BUFFET",
    "hours": {
      "Monday": "7A-1130A/1230P-430P",
      "Tuesday": "7A-1130A/1230P-430P",
      "Wednesday": "7A-1130A/1230P-430P",
      "Thursday": "7A-1130A/1230P-430P",
      "Friday": "7A-1130A/1230P-430P",
      "Saturday": "7A-1130A/1230P-430P",
      "Sunday": "7A-1130A/1230P-430P"
    }
  },
  {
    "category": "Food",
    "name": "DOLMA",
    "kind": "MEDITERRANEAN",
    "hours": {
      "Monday": null,
      "Tuesday": "530P-1030P",
      "Wednesday": "530P-1030P",
      "Thursday": "530P-1030P",
      "Friday": "530P-1030P",
      "Saturday": "530P-1030P",
      "Sunday": "530P-1030P"
    }
  },
  {
    "category": "Food",
    "name": "AROMAS",
    "kind": "COFFEE",
    "hours": {
      "Monday": "6A-11P",
      "Tuesday": "6A-11P",
      "Wednesday": "6A-11P",
      "Thursday": "6A-11P",
      "Friday": "6A-11P",
      "Saturday": "6A-11P",
      "Sunday": "6A-11P"
    }
  },
  {
    "category": "Food",
    "name": "ASIANA",
    "kind": "ASIAN",
    "hours": {
      "Monday": "530P-1030P",
      "Tuesday": "530P-1030P",
      "Wednesday": null,
      "Thursday": "530P-1030P",
      "Friday": "530P-1030P",
      "Saturday": "530P-1030P",
      "Sunday": null
    }
  },
  {
    "category": "Food",
    "name": "LA COSANA",
    "kind": "MEXICAN",
    "hours": {
      "Monday": "6P-11P",
      "Tuesday": null,
      "Wednesday": "6P-11P",
      "Thursday": "6P-11P",
      "Friday": "6P-11P",
      "Saturday": "6P-11P",
      "Sunday": "6P-11P"
    }
  },
  {
    "category": "Food",
    "name": "PELICANOS",
    "kind": "CARRIBEAN",
    "hours": {
      "Monday": "1130-4P",
      "Tuesday": "1130-4P",
      "Wednesday": "1130-4P",
      "Thursday": "1130-4P",
      "Friday": "7A-4P",
      "Saturday": "7A-4P",
      "Sunday": "7A-4P"
    }
  },
  {
    "category": "Drinks",
    "name": "MEJORADA",
    "kind": "COCKTAILS",
    "hours": {
      "Monday": "5P-11P",
      "Tuesday": "5P-11P",
      "Wednesday": "5P-11P",
      "Thursday": "5P-11P",
      "Friday": "5P-11P",
      "Saturday": "5P-11P",
      "Sunday": "5P-11P"
    }
  },
  {
    "category": "Drinks",
    "name": "TEQUILERIA",
    "kind": "TEQUILA",
    "hours": {
      "Monday": null,
      "Tuesday": null,
      "Wednesday": null,
      "Thursday": null,
      "Friday": "4P-11P",
      "Saturday": "4P-11P",
      "Sunday": null
    }
  },
  {
    "category": "Drinks",
    "name": "TRADE WINDS",
    "kind": "POOL/SWIM UP",
    "hours": {
      "Monday": "10A-6P",
      "Tuesday": "10A-6P",
      "Wednesday": "10A-6P",
      "Thursday": "10A-6P",
      "Friday": "10A-6P",
      "Saturday": "10A-6P",
      "Sunday": "10A-6P"
    }
  },
  {
    "category": "Drinks",
    "name": "LOBBY",
    "kind": "BAR",
    "hours": {
      "Monday": "10A-11P",
      "Tuesday": "10A-11P",
      "Wednesday": "10A-11P",
      "Thursday": "10A-11P",
      "Friday": "10A-11P",
      "Saturday": "10A-11P",
      "Sunday": "10A-11P"
    }
  },
  {
    "category": "Drinks",
    "name": "24HR",
    "kind": "LOUNGE",
    "hours": {
      "Monday": "12P-11P",
      "Tuesday": "12P-11P",
      "Wednesday": "12P-11P",
      "Thursday": "12P-11P",
      "Friday": "12P-11P",
      "Saturday": "12P-11P",
      "Sunday": "12P-11P"
    }
  }
]

WEEKDAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def parse_time_token(tok, default_meridiem=None):
    """
    Parse a time token like '7A', '1130A', '530P', '1130', '4P' into minutes since midnight.
    If meridiem is missing, try to infer from default_meridiem. If still missing, assume AM.
    """
    tok = tok.strip().upper()
    m = re.fullmatch(r"(\d{1,2})(\d{2})?\s*([AP])?", tok)
    if not m:
        return None
    hour = int(m.group(1))
    minute = int(m.group(2) or 0)
    mer = m.group(3) or default_meridiem
    if mer is None:
        # Heuristic: assume AM if missing
        mer = 'A'
    # Normalize 12-hour to 24-hour
    if mer == 'A':
        if hour == 12:
            hour = 0
    else:
        if hour != 12:
            hour += 12
    return hour*60 + minute

def parse_range(segment):
    """
    Parse a single time range like '7A-1130A' or '1130-4P' -> (start_min, end_min).
    Infers missing meridiem on the start from the end when possible.
    """
    seg = segment.strip().upper()
    if seg in ('X', '', 'CLOSED'):
        return None
    if '-' not in seg:
        return None
    start_tok, end_tok = [s.strip() for s in seg.split('-', 1)]
    # infer meridiem for start from end if start missing
    end_mer_m = re.search(r'([AP])\b', end_tok)
    end_mer = end_mer_m.group(1) if end_mer_m else None
    start_mins = parse_time_token(start_tok, default_meridiem=('A' if end_mer == 'P' else end_mer))
    end_mins = parse_time_token(end_tok, default_meridiem=end_mer or 'A')
    if start_mins is None or end_mins is None:
        return None
    # Handle wrap past midnight (if end <= start, assume end is next day)
    if end_mins <= start_mins:
        end_mins += 24*60
    return (start_mins, end_mins)

def parse_hours_string(hs):
    """
    '7A-1130A/1230P-430P' -> list of (start,end) minute pairs
    """
    if hs is None:
        return []
    hs = str(hs).strip()
    if hs.upper() in ('X', 'CLOSED', ''):
        return []
    parts = [p for p in re.split(r'[\\/]+', hs) if p.strip()]
    ranges = []
    for p in parts:
        r = parse_range(p)
        if r:
            ranges.append(r)
    return ranges

def is_open_at(day, t_minutes):
    """Return list of (record, close_minutes_today) that are open at t_minutes on the given day."""
    results = []
    for rec in SCHEDULE:
        hs = rec["hours"].get(day)
        intervals = parse_hours_string(hs)
        for (start, end) in intervals:
            if start <= t_minutes < end:
                # Clamp closing time into today's 0..1440 for display
                close_today = min(end, 24*60)
                results.append((rec, close_today))
                break
    return results

def minutes_to_string(m):
    """Convert minutes since midnight to 'H:MM AM/PM' string."""
    m = m % (24*60)
    hour = m // 60
    minute = m % 60
    mer = 'AM' if hour < 12 else 'PM'
    hr12 = hour % 12
    if hr12 == 0:
        hr12 = 12
    return f"{hr12}:{minute:02d} {mer}"

st.title("What’s Open Right Now")
st.caption("Hyatt Vivid Playa del Carmen — restaurants & bars")

col1, col2 = st.columns(2)
with col1:
    # Default to today
    today_idx = datetime.now().weekday()  # Monday=0
    default_day = WEEKDAYS[today_idx]
    day = st.selectbox("Day of week", WEEKDAYS, index=WEEKDAYS.index(default_day))
with col2:
    now = datetime.now()
    default_time = time(now.hour, now.minute)
    pick_time = st.time_input("Time", value=default_time, step=300)  # 5-minute steps

t_minutes = pick_time.hour*60 + pick_time.minute

open_list = is_open_at(day, t_minutes)

# Group by category
grouped = { }
for rec, close_m in open_list:
    cat = rec["category"] or "Other"
    grouped.setdefault(cat, []).append((rec, close_m))

if not open_list:
    st.info("Nothing appears to be open at this time for the selected day. Try another time or day.")
else:
    for cat in sorted(grouped.keys()):
        with st.expander(f"\N{bell} {cat} — {len(grouped[cat])} open", expanded=True):
            for rec, close_m in sorted(grouped[cat], key=lambda x: (x[0]["kind"], x[0]["name"])):
                name = rec["name"].title()
                kind = rec["kind"].title()
                close_str = minutes_to_string(close_m)
                st.markdown(f"**{name}**  \\*{kind}*  \\Closes at **{close_str}**")

# Show a small legend / help
with st.popover("How are hours parsed?"):
    st.write(
        "We parse entries like `7A-1130A/1230P-430P`. "
        "`X` or blank means closed. If a start time is missing AM/PM (e.g., `1130-4P`), "
        "we infer it from the end time."
    )
