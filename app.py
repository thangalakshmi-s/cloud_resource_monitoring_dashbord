import streamlit as st

st.markdown("""
<style>
#MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

import pandas as pd
import boto3
from botocore.exceptions import ClientError, BotoCoreError
from datetime import datetime, timedelta, timezone

# ============================================================
# AWS CLOUD RESOURCE MONITORING DASHBOARD
# Professional sidebar navigation + real AWS data
# Region: Sydney (ap-southeast-2)
# ============================================================

REGION = "ap-southeast-2"
CPU_ALERT_LIMIT = 80
REFRESH_SECONDS = 60
S3_SCAN_LIMIT = 5000

st.set_page_config(
    page_title="AWS Cloud Operations",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- THEME + STYLES ---------------------------
# Theme choice is a user-controlled setting in the sidebar.
if "dashboard_theme" not in st.session_state:
    st.session_state["dashboard_theme"] = "Dark"

theme_choice = st.session_state["dashboard_theme"]
if theme_choice == "Dark":
    THEME = {
        "app": "#0b1120", "sidebar1": "#101a2d", "sidebar2": "#0b1220",
        "panel": "#111c2f", "border": "#26364c", "text": "#f3f7fc",
        "muted": "#a9bad0", "navmuted": "#8295ae", "hero1": "#14243b",
        "hero2": "#101827", "accent": "#70b7ff", "selected": "#15325a",
        "table": "#111c2f",
    }
else:
    THEME = {
        "app": "#f4f7fb", "sidebar1": "#ffffff", "sidebar2": "#edf3fa",
        "panel": "#ffffff", "border": "#d7e0eb", "text": "#172338",
        "muted": "#52647b", "navmuted": "#62748b", "hero1": "#e7f1ff",
        "hero2": "#ffffff", "accent": "#075fc7", "selected": "#dcecff",
        "table": "#ffffff",
    }

st.markdown(f"""
<style>
.stApp {{ background: {THEME['app']}; color: {THEME['text']}; }}
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg,{THEME['sidebar1']} 0%,{THEME['sidebar2']} 100%);
    border-right: 1px solid {THEME['border']};
}}
[data-testid="stSidebar"] > div {{ padding-top: 1.4rem; }}
.brand {{ font-size: 1.28rem; font-weight: 800; letter-spacing: .2px;
    color: {THEME['text']}; margin: .25rem 0 .15rem 0; }}
.brand-sub {{ color: {THEME['muted']}; font-size: .78rem; margin-bottom: 1.25rem; }}
.nav-label {{ color: {THEME['navmuted']}; font-size: .72rem; font-weight: 750;
    text-transform: uppercase; letter-spacing: 1.4px; margin: 1.1rem 0 .45rem .25rem; }}
div[data-testid="stMetric"] {{ background: {THEME['panel']}; border: 1px solid {THEME['border']};
    padding: 7px 9px; border-radius: 10px; }}
div[data-testid="stMetricLabel"] {{ color: {THEME['muted']}; }}
h1, h2, h3, p, label {{ color: {THEME['text']}; }}
.block-container {{ padding-top: .5rem; padding-bottom: .4rem; }}
.hero {{ padding: 1.3rem 1.5rem; border: 1px solid {THEME['border']};
    border-radius: 16px; background: linear-gradient(120deg,{THEME['hero1']},{THEME['hero2']});
    margin-bottom: 1.2rem; }}
.hero-kicker {{ color:{THEME['accent']}; font-size:.78rem; font-weight:700;
    letter-spacing:1.3px; text-transform:uppercase; }}
.hero-title {{ color:{THEME['text']}; font-size:1.8rem; font-weight:800; margin:.3rem 0; }}
.hero-text {{ color:{THEME['muted']}; font-size:.94rem; }}
.section-note {{ color:{THEME['muted']}; font-size:.84rem; }}
div.stButton > button {{ border-radius: 9px; font-weight: 650; }}
div[role="radiogroup"] {{ gap: .4rem; }}
div[role="radiogroup"] label {{ border: 1px solid {THEME['border']}; border-radius: 9px;
    padding: .55rem .7rem; background: {THEME['panel']}; }}
div[role="radiogroup"] label:has(input:checked) {{ border-color: {THEME['accent']}; background: {THEME['selected']}; }}
hr {{ border-color: {THEME['border']}; }}
[data-testid="stDataFrame"] {{ border: 1px solid {THEME['border']}; border-radius: 10px; }}

/* Enterprise-style visual polish only: data and AWS logic remain unchanged */
.block-container {{ max-width: 1800px; padding-top: .45rem; padding-bottom: .35rem; padding-left: 1rem; padding-right: 1rem; }}
.hero {{ padding: .65rem 1rem; border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,.12); position: relative; overflow: hidden; }}
.hero:after {{ content: ""; position: absolute; width: 190px; height: 190px; right: -55px; top: -70px; border-radius: 50%; border: 1px solid {THEME['border']}; box-shadow: 0 0 0 24px rgba(112,183,255,.035), 0 0 0 48px rgba(112,183,255,.025); }}
.hero-title {{ font-size: 1.35rem; letter-spacing: -.3px; margin: .12rem 0; }}
.hero-text {{ max-width: 720px; line-height: 1.25; font-size: .78rem; }}
div[data-testid="stMetric"] {{ min-height: 72px; border-radius: 15px; box-shadow: 0 5px 18px rgba(0,0,0,.07); transition: transform .15s ease, border-color .15s ease; }}
div[data-testid="stMetric"]:hover {{ transform: translateY(-2px); border-color: {THEME['accent']}; }}
div[data-testid="stMetricValue"] {{ font-weight: 800; letter-spacing: -.4px; }}
[data-testid="stSidebar"] {{ box-shadow: 5px 0 24px rgba(0,0,0,.06); }}
.brand {{ font-size: 1.35rem; letter-spacing: -.3px; }}
.brand-sub {{ letter-spacing: 1.1px; font-size: .68rem; }}
[data-testid="stRadio"] label p {{ font-weight: 600; }}
.stButton > button {{ min-height: 2.7rem; transition: all .15s ease; }}
.stButton > button:hover {{ border-color: {THEME['accent']}; transform: translateY(-1px); }}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"], [data-testid="stVegaLiteChart"] {{ border-radius: 14px; }}
[data-testid="stVegaLiteChart"] {{ overflow: visible !important; min-height: 220px; }}
[data-testid="stAlert"] {{ border-radius: 12px; }}
.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; }}
@media (max-width: 900px) {{ .block-container {{ padding-left: 1rem; padding-right: 1rem; }} .hero-title {{ font-size: 1.6rem; }} }}
/* Startup-style overview polish */
[data-testid="stMetric"] {{ background: linear-gradient(145deg, {THEME['panel']}, {THEME['hero2']}); border: 1px solid {THEME['border']}; border-radius: 15px; padding: .45rem .6rem; }}
[data-testid="stMetricLabel"] p {{ font-size: .82rem; font-weight: 650; }}
[data-testid="stMetricValue"] {{ font-size: 1.25rem; }}
section[data-testid="stMain"] h2 {{ letter-spacing: -.3px; }}
.panel-title {{ font-size: .88rem; font-weight: 750; margin: 0 0 .25rem 0; }}
.panel-subtitle {{ font-size: .7rem; color: {THEME['muted']}; margin-top: -.25rem; margin-bottom: .3rem; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 15px; }}

[data-testid="stAppDeployButton"] {{
    display: none !important;
}}

/* Make sidebar navigation items uniform */
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] {{
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
    width: 100%;
}}

[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label {{
    box-sizing: border-box;
    width: 100%;
    min-height: 44px;
    margin: 0;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    border-radius: 9px;
}}

[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label > div {{
    display: flex;
    align-items: center;
}}

</style>
""", unsafe_allow_html=True)

# --------------------------- AWS SESSION ---------------------------
@st.cache_resource
def aws_session():
    return boto3.Session(region_name=REGION)

@st.cache_data(ttl=60, show_spinner=False)
def load_ec2_and_volumes():
    session = aws_session()
    ec2, cw = session.client("ec2"), session.client("cloudwatch")
    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=3)
    instances = []

    for page in ec2.get_paginator("describe_instances").paginate():
        for reservation in page.get("Reservations", []):
            for item in reservation.get("Instances", []):
                tags = {t["Key"]: t["Value"] for t in item.get("Tags", [])}
                iid = item["InstanceId"]
                state = item.get("State", {}).get("Name", "unknown").upper()
                row = {
                    "Name": tags.get("Name", iid), "Instance ID": iid, "State": state,
                    "Instance Type": item.get("InstanceType", "—"),
                    "Availability Zone": item.get("Placement", {}).get("AvailabilityZone", "—"),
                    "Private IP": item.get("PrivateIpAddress", "—"), "Public IP": item.get("PublicIpAddress", "—"),
                    "Launch Time": str(item.get("LaunchTime", "—")), "CPU (%)": None,
                    "Memory Used (%)": None, "Disk Used (%)": None,
                    "Network In (MiB)": None, "Network Out (MiB)": None, "CPU Trend": [],
                    "Memory Trend": [], "Disk Trend": [],
                }
                if state == "RUNNING":
                    for metric, key, stat in [
                        ("CPUUtilization", "CPU (%)", "Average"),
                        ("NetworkIn", "Network In (MiB)", "Sum"),
                        ("NetworkOut", "Network Out (MiB)", "Sum"),
                    ]:
                        try:
                            r = cw.get_metric_statistics(
                                Namespace="AWS/EC2", MetricName=metric,
                                Dimensions=[{"Name": "InstanceId", "Value": iid}],
                                StartTime=start, EndTime=now, Period=300, Statistics=[stat],
                            )
                            pts = sorted(r.get("Datapoints", []), key=lambda p: p["Timestamp"])
                            if metric == "CPUUtilization":
                                row["CPU Trend"] = [
                                    {"Time": p["Timestamp"].astimezone().strftime("%H:%M"), "CPU (%)": round(p["Average"], 2)}
                                    for p in pts
                                ]
                                if pts: row[key] = round(pts[-1]["Average"], 2)
                            elif pts:
                                row[key] = round(pts[-1].get("Sum", 0) / (1024 * 1024), 3)
                        except (ClientError, BotoCoreError):
                            pass
                    # CWAgent metrics can include extra dimensions (for example, path/device for disk).
                    for metric_name, value_key, trend_key in [
                        ("mem_used_percent", "Memory Used (%)", "Memory Trend"),
                        ("disk_used_percent", "Disk Used (%)", "Disk Trend"),
                    ]:
                        try:
                            listed = cw.list_metrics(
                                Namespace="CWAgent", MetricName=metric_name,
                                Dimensions=[{"Name": "InstanceId", "Value": iid}],
                            )
                            series = []
                            for metric_def in listed.get("Metrics", []):
                                dims = metric_def.get("Dimensions", [])
                                if not any(d.get("Name") == "InstanceId" and d.get("Value") == iid for d in dims):
                                    continue
                                result = cw.get_metric_statistics(
                                    Namespace="CWAgent", MetricName=metric_name,
                                    Dimensions=dims, StartTime=start, EndTime=now,
                                    Period=300, Statistics=["Average"],
                                )
                                pts = sorted(result.get("Datapoints", []), key=lambda p: p["Timestamp"])
                                if pts:
                                    # For disk, use the root mount if AWS returns several filesystems.
                                    dim_map = {d["Name"]: d["Value"] for d in dims}
                                    if metric_name == "disk_used_percent" and dim_map.get("path") not in (None, "/"):
                                        continue
                                    series.extend(pts)
                            series.sort(key=lambda p: p["Timestamp"])
                            if series:
                                row[value_key] = round(series[-1]["Average"], 2)
                                row[trend_key] = [
                                    {"Time": p["Timestamp"].astimezone().strftime("%H:%M"), value_key: round(p["Average"], 2)}
                                    for p in series
                                ]
                        except (ClientError, BotoCoreError):
                            pass
                instances.append(row)

    volumes = []
    for page in ec2.get_paginator("describe_volumes").paginate():
        for vol in page.get("Volumes", []):
            vid = vol.get("VolumeId", "—")
            attached = ", ".join(a.get("InstanceId", "") for a in vol.get("Attachments", [])) or "Not attached"
            row = {
                "Volume ID": vid, "State": vol.get("State", "unknown"), "Size (GiB)": vol.get("Size", 0),
                "Type": vol.get("VolumeType", "—"), "Availability Zone": vol.get("AvailabilityZone", "—"),
                "Attached Instance": attached, "Encrypted": vol.get("Encrypted", False),
                "Created": str(vol.get("CreateTime", "—")), "Read Bytes (last 5 min)": None,
                "Write Bytes (last 5 min)": None, "Read Ops (last 5 min)": None,
                "Write Ops (last 5 min)": None, "EBS Trend": [],
            }
            metric_points = {}
            for metric, key in [
                ("VolumeReadBytes", "Read Bytes (last 5 min)"),
                ("VolumeWriteBytes", "Write Bytes (last 5 min)"),
                ("VolumeReadOps", "Read Ops (last 5 min)"),
                ("VolumeWriteOps", "Write Ops (last 5 min)"),
            ]:
                try:
                    r = cw.get_metric_statistics(
                        Namespace="AWS/EBS", MetricName=metric,
                        Dimensions=[{"Name": "VolumeId", "Value": vid}],
                        StartTime=start, EndTime=now, Period=300, Statistics=["Sum"],
                    )
                    pts = sorted(r.get("Datapoints", []), key=lambda p: p["Timestamp"])
                    metric_points[metric] = pts
                    if pts:
                        val = pts[-1].get("Sum", 0)
                        row[key] = int(val) if "Ops" in metric else round(val, 2)
                except (ClientError, BotoCoreError):
                    metric_points[metric] = []
            timestamps = sorted({p["Timestamp"] for pts in metric_points.values() for p in pts})
            for ts in timestamps:
                point = {"Time": ts.astimezone().strftime("%H:%M")}
                for metric in ["VolumeReadBytes", "VolumeWriteBytes", "VolumeReadOps", "VolumeWriteOps"]:
                    match = next((p for p in metric_points.get(metric, []) if p["Timestamp"] == ts), None)
                    point[metric] = match.get("Sum", 0) if match else None
                row["EBS Trend"].append(point)
            volumes.append(row)
    return instances, volumes

@st.cache_data(ttl=300, show_spinner=False)
def load_s3_summary():
    s3 = aws_session().client("s3")
    rows = []
    for bucket in s3.list_buckets().get("Buckets", []):
        name = bucket["Name"]
        region, count, total, capped, note = "unknown", 0, 0, False, "Scanned"
        try:
            region = s3.get_bucket_location(Bucket=name).get("LocationConstraint") or "us-east-1"
            if region == REGION:
                for page in s3.get_paginator("list_objects_v2").paginate(Bucket=name, PaginationConfig={"PageSize": 1000}):
                    contents = page.get("Contents", [])
                    count += len(contents)
                    total += sum(obj.get("Size", 0) for obj in contents)
                    if count >= S3_SCAN_LIMIT:
                        capped = bool(page.get("IsTruncated", False))
                        break
            else:
                note = "Bucket is in another region; object scan skipped"
        except ClientError as exc:
            note = exc.response.get("Error", {}).get("Code", "Access denied")
        rows.append({
            "Bucket": name, "Region": region, "Created": str(bucket.get("CreationDate", "—")),
            "Objects scanned": count, "Scanned size (MiB)": round(total / (1024 * 1024), 3),
            "Scan note": "Capped at 5,000 objects" if capped else note,
        })
    return rows

@st.cache_data(ttl=300, show_spinner=False)
def load_cloudwatch_alarms():
    cw = aws_session().client("cloudwatch")
    rows = []
    for page in cw.get_paginator("describe_alarms").paginate():
        for alarm in page.get("MetricAlarms", []):
            rows.append({
                "Alarm": alarm.get("AlarmName", "—"), "State": alarm.get("StateValue", "UNKNOWN"),
                "Metric": alarm.get("MetricName", "—"), "Namespace": alarm.get("Namespace", "—"),
                "Reason": alarm.get("StateReason", "—"),
            })
    return rows

def clear_cached_data():
    load_ec2_and_volumes.clear()
    load_s3_summary.clear()
    load_cloudwatch_alarms.clear()

# --------------------------- SIDEBAR NAVIGATION ---------------------------
st.sidebar.markdown('<div class="brand">☁️ AWS Cloud Ops</div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="brand-sub">RESOURCE MONITORING CONSOLE</div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="nav-label">WORKSPACE</div>', unsafe_allow_html=True)
page = st.sidebar.radio(
    "Main navigation",
    ["Overview", "EC2 Instances", "EBS Storage", "S3 Buckets", "Network", "Alerts & Alarms"],
    key="main_navigation",
    label_visibility="collapsed",
)
st.sidebar.markdown("---")
st.sidebar.markdown('<div class="nav-label">SETTINGS</div>', unsafe_allow_html=True)
st.sidebar.caption("Appearance / Theme")
st.sidebar.radio(
    "Choose dashboard theme",
    ["Dark", "Light"],
    key="dashboard_theme",
    horizontal=True,
    label_visibility="collapsed",
)
st.sidebar.caption(f"Region: `{REGION}`")
auto_refresh = st.sidebar.toggle("Auto-refresh (60 sec)", value=True)
if st.sidebar.button("↻ Refresh data", use_container_width=True):
    clear_cached_data()
    st.rerun()
st.sidebar.markdown("---")
st.sidebar.caption("Live AWS account data via boto3")
# st.sidebar.caption("Credentials are read from your local AWS configuration; never put keys in this file.")
if auto_refresh:
    try:
        from streamlit_autorefresh import st_autorefresh
        st_autorefresh(interval=REFRESH_SECONDS * 1000, key="aws_ops_refresh")
    except ImportError:
        st.sidebar.info("Optional auto-refresh: `python -m pip install streamlit-autorefresh`")

# --------------------------- LOAD DATA ---------------------------
try:
    with st.spinner("Connecting to AWS and loading resource inventory..."):
        instance_rows, volume_rows = load_ec2_and_volumes()
        s3_rows, alarm_rows = load_s3_summary(), load_cloudwatch_alarms()
except (ClientError, BotoCoreError) as exc:
    st.error("AWS could not return dashboard data. Check IAM read permissions.")
    st.code(str(exc))
    st.stop()
except Exception as exc:
    st.error(f"Dashboard loading error: {exc}")
    st.stop()

instances_df, volumes_df = pd.DataFrame(instance_rows), pd.DataFrame(volume_rows)
s3_df, alarms_df = pd.DataFrame(s3_rows), pd.DataFrame(alarm_rows)
total_instances = len(instances_df)
running_count = int((instances_df["State"] == "RUNNING").sum()) if total_instances else 0
stopped_count = int((instances_df["State"] == "STOPPED").sum()) if total_instances else 0
cpu_values = pd.to_numeric(instances_df.get("CPU (%)", pd.Series(dtype=float)), errors="coerce")
high_cpu_count = int((cpu_values > CPU_ALERT_LIMIT).sum())
total_volumes = len(volumes_df)
total_gib = int(pd.to_numeric(volumes_df.get("Size (GiB)", pd.Series(dtype=float)), errors="coerce").fillna(0).sum())
alarm_count = len(alarms_df)
alarm_in_alarm = int((alarms_df["State"] == "ALARM").sum()) if alarm_count else 0

# Common header and resource KPI strip
st.markdown(f"""
<div class="hero">
  <div class="hero-kicker">CLOUD OPERATIONS / SYDNEY REGION</div>
  <div class="hero-title">AWS Resource Monitoring</div>
  <div class="hero-text">A unified view of compute, storage, networking and operational alerts.</div>
</div>
""", unsafe_allow_html=True)
if page != "Overview":
    
    st.markdown("""
    <style>
    div[data-testid="stMetric"] {
        height: 125px;
        box-sizing: border-box;
        padding: 16px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 10px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    div[data-testid="stMetricLabel"] {
        min-height: 24px;
    }

    div[data-testid="stMetricDelta"] {
        min-height: 24px;
    }
    </style>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("EC2 instances", total_instances, " ")
    k2.metric("Running", running_count)
    k3.metric("Stopped", stopped_count)
    k4.metric("EBS capacity", f"{total_gib} GiB", f"{total_volumes} volumes")
    k5.metric("Active alarms", alarm_in_alarm, f"{alarm_count} configured")

# --------------------------- PAGES ---------------------------
if page == "Overview":
    # Executive overview layout. All figures are sourced from the existing AWS data loaders.
    st.markdown("### AWS Cloud Resource Monitoring  ·  Sydney (ap-southeast-2)")
    st.caption("Live infrastructure insights · Updated on refresh")

    # Four primary KPI cards, matching the requested reference layout.
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("EC2 INSTANCES", total_instances, f"{running_count} running")
    k2.metric("EBS VOLUMES", total_volumes, f"{total_gib} GiB provisioned")
    k3.metric("S3 BUCKETS", len(s3_df), "Inventory discovered")
    k4.metric("ACTIVE ALARMS", alarm_in_alarm, f"{alarm_count} configured")

    st.markdown("#### Infrastructure overview")
    left, middle, right = st.columns([1.35, 1.05, 1.0], gap="medium")

    with left:
        with st.container(height=316,border=True):
            st.markdown('<div class="panel-title">☁ Resource overview</div>', unsafe_allow_html=True)
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("EC2", total_instances)
            r2.metric("EBS", total_volumes)
            r3.metric("S3", len(s3_df))
            r4.metric("Alarms", alarm_count)
            st.caption("Resources discovered from your configured AWS region and account permissions.")

    with middle:
        with st.container(border=True):
            st.markdown('<div class="panel-title">● Instance status</div>', unsafe_allow_html=True)
            if total_instances:
                state_counts = instances_df["State"].value_counts().to_dict()
                donut_values = [{"state": str(k).title(), "count": int(v)} for k, v in state_counts.items()]
                donut_spec = {
                    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                    "data": {"values": donut_values},
                    "mark": {"type": "arc", "innerRadius": 52, "outerRadius": 76, "cornerRadius": 3},
                    "encoding": {
                        "theta": {"field": "count", "type": "quantitative"},
                        "color": {"field": "state", "type": "nominal", "scale": {"domain": ["Running", "Stopped", "Pending", "Stopping", "Terminated"], "range": ["#28d17c", "#f5b942", "#56a7ff", "#ff9c43", "#f05b72"]}, "legend": {"orient": "bottom", "title": None}},
                        "tooltip": [{"field": "state", "type": "nominal"}, {"field": "count", "type": "quantitative"}]
                    },
                    "view": {"stroke": None},
                    "height": 175,
                }
                st.vega_lite_chart(donut_spec, use_container_width=True, theme=None, height=220)
                st.caption(f"{running_count} running · {stopped_count} stopped · {total_instances} total")
            else:
                st.info("No EC2 instances found in this region.")

    with right:
        with st.container(height=316,border=True):
            st.markdown('<div class="panel-title">♧ Recent alerts</div>', unsafe_allow_html=True)
            alert_messages = []
            for row in instance_rows:
                if row["State"] == "STOPPED": alert_messages.append(("warning", f"EC2 stopped: {row['Name']}"))
                if row.get("CPU (%)") is not None and row["CPU (%)"] > CPU_ALERT_LIMIT: alert_messages.append(("error", f"High CPU: {row['Name']} — {row['CPU (%)']}%"))
            
            for row in volume_rows:
                if row["State"] == "available":
                    volume_id = row.get("Volume ID", "Unknown")
                    size = row.get("Size", "N/A")
                    zone = row.get("Availability Zone", "N/A")
                    message = (
                        f"Unattached EBS Volume: {volume_id}\n"
                        f"State: available | Size: {size} GiB | Zone: {zone}"
                    )
                    alert_messages.append(("warning", message))

            if alarm_in_alarm: alert_messages.append(("error", f"{alarm_in_alarm} CloudWatch alarm(s) in ALARM state"))
            if alert_messages:
                for kind, message in alert_messages[:4]:
                    if kind == "error": st.error(message)
                    else: st.warning(message)
            else:
                st.success("No active dashboard alerts")
                st.caption("No stopped instances, high CPU readings, or active CloudWatch alarms were detected by these rules.")

    st.markdown("#### Utilization trends")
    mem_col, disk_col = st.columns(2, gap="medium")
    with mem_col:
        with st.container(height=280,border=True):
            st.markdown('<div class="panel-title">▰ Memory usage</div>', unsafe_allow_html=True)
            memory_points = []
            for row in instance_rows:
                for point in row.get("Memory Trend", []):
                    memory_points.append({"Time": point.get("Time"), "Instance": row.get("Name", row.get("Instance ID")), "Memory used (%)": point.get("Memory Used (%)")})
            if memory_points:
                mem_df = pd.DataFrame(memory_points)
                st.line_chart(mem_df.pivot_table(index="Time", columns="Instance", values="Memory used (%)", aggfunc="mean"), height=135)
                latest = pd.to_numeric(instances_df.get("Memory Used (%)", pd.Series(dtype=float)), errors="coerce").dropna()
                if not latest.empty: st.caption(f"Latest reported memory use: {latest.mean():.1f}% average across reporting instances")
            else:
                memory_latest = instances_df[["Name", "Memory Used (%)"]].copy() if total_instances else pd.DataFrame()
                if not memory_latest.empty:
                    memory_latest["Memory Used (%)"] = pd.to_numeric(memory_latest["Memory Used (%)"], errors="coerce")
                    memory_latest = memory_latest.dropna()
                if not memory_latest.empty: st.bar_chart(memory_latest.set_index("Name"), height=135)
                else: st.info("Memory metrics will appear here when CloudWatch Agent datapoints are available.")
    with disk_col:
        with st.container(height=280,border=True):
            st.markdown('<div class="panel-title">▰ Disk usage · root filesystem</div>', unsafe_allow_html=True)
            disk_points = []
            for row in instance_rows:
                for point in row.get("Disk Trend", []):
                    disk_points.append({"Time": point.get("Time"), "Instance": row.get("Name", row.get("Instance ID")), "Disk used (%)": point.get("Disk Used (%)")})
            if disk_points:
                disk_df = pd.DataFrame(disk_points)
                st.line_chart(disk_df.pivot_table(index="Time", columns="Instance", values="Disk used (%)", aggfunc="mean"), height=135)
                latest = pd.to_numeric(instances_df.get("Disk Used (%)", pd.Series(dtype=float)), errors="coerce").dropna()
                if not latest.empty: st.caption(f"Latest reported disk use: {latest.mean():.1f}% average across reporting instances")
            else:
                disk_latest = instances_df[["Name", "Disk Used (%)"]].copy() if total_instances else pd.DataFrame()
                if not disk_latest.empty:
                    disk_latest["Disk Used (%)"] = pd.to_numeric(disk_latest["Disk Used (%)"], errors="coerce")
                    disk_latest = disk_latest.dropna()
                if not disk_latest.empty: st.bar_chart(disk_latest.set_index("Name"), height=135)
                else: st.info("Disk metrics will appear here when CloudWatch Agent datapoints are available.")

    inventory_col, action_col = st.columns([1.55, 1.0], gap="medium")
    with inventory_col:
        with st.container(height=273,border=True):
            st.markdown('<div class="panel-title">▦ EC2 instance inventory</div>', unsafe_allow_html=True)
            if total_instances:
                display_cols = ["Name", "Instance ID", "Instance Type", "Availability Zone", "State", "CPU (%)"]
                st.dataframe(instances_df[[c for c in display_cols if c in instances_df.columns]], hide_index=True, use_container_width=True, height=105)
            else:
                st.info("No EC2 instances to display.")
    with action_col:
        with st.container(border=True):
            st.markdown('<div class="panel-title">↗ Resource inventory</div>', unsafe_allow_html=True)
            inventory = pd.DataFrame([
                {"Service": "EC2 Instances", "Total": total_instances, "Status": f"{running_count} running"},
                {"Service": "EBS Volumes", "Total": total_volumes, "Status": f"{total_gib} GiB"},
                {"Service": "S3 Buckets", "Total": len(s3_df), "Status": "Discovered"},
                {"Service": "CloudWatch Alarms", "Total": alarm_count, "Status": f"{alarm_in_alarm} in alarm"},
            ])
            st.dataframe(inventory, hide_index=True, use_container_width=True, height=155)
            if st.button("↻ Refresh dashboard data", use_container_width=True, key="overview_refresh"):
                clear_cached_data()
                st.rerun()

elif page == "EC2 Instances":
    st.subheader("EC2 Instances")
    if instances_df.empty:
        st.info("No EC2 instances found.")
    else:
        c1, c2 = st.columns(2)
        state_options = ["All"] + sorted(instances_df["State"].dropna().unique().tolist())
        type_options = ["All"] + sorted(instances_df["Instance Type"].dropna().unique().tolist())
        state_filter = c1.selectbox("Instance state", state_options)
        type_filter = c2.selectbox("Instance type", type_options)
        view = instances_df.copy()
        if state_filter != "All": view = view[view["State"] == state_filter]
        if type_filter != "All": view = view[view["Instance Type"] == type_filter]
        st.dataframe(view.drop(columns=["CPU Trend"]), hide_index=True, width="stretch")
        cpu = instances_df[["Name", "CPU (%)"]].copy()
        cpu["CPU (%)"] = pd.to_numeric(cpu["CPU (%)"], errors="coerce")
        cpu = cpu.dropna()
        if not cpu.empty:
            st.markdown("**Latest CPU utilization**")
            st.bar_chart(cpu.set_index("Name"))
        trend_options = [r["Instance ID"] for r in instance_rows if r.get("CPU Trend")]
        if trend_options:
            selected = st.selectbox("CPU trend instance", trend_options)
            trend = pd.DataFrame(next(r for r in instance_rows if r["Instance ID"] == selected)["CPU Trend"])
            if not trend.empty: st.line_chart(trend.set_index("Time"))
        usage_instances = [r for r in instance_rows if r.get("Memory Trend") or r.get("Disk Trend")]
        if usage_instances:
            selected_usage = st.selectbox("Memory/disk trend instance", [r["Instance ID"] for r in usage_instances])
            chosen = next(r for r in usage_instances if r["Instance ID"] == selected_usage)
            trend_cols = st.columns(2)
            with trend_cols[0]:
                st.markdown("**Memory used (%) trend**")
                if chosen["Memory Trend"]: st.line_chart(pd.DataFrame(chosen["Memory Trend"]).set_index("Time"))
                else: st.info("No memory trend data available.")
            with trend_cols[1]:
                st.markdown("**Root disk used (%) trend**")
                if chosen["Disk Trend"]: st.line_chart(pd.DataFrame(chosen["Disk Trend"]).set_index("Time"))
                else: st.info("No root disk trend data available.")

elif page == "EBS Storage":
    st.subheader("EBS Storage")
    st.caption("Provisioned size is not the same as used filesystem space inside the operating system.")
    if volumes_df.empty:
        st.info("No EBS volumes found.")
    else:
        st.dataframe(volumes_df.drop(columns=["EBS Trend"]), hide_index=True, width="stretch")
        st.markdown("**Provisioned capacity by volume**")
        st.bar_chart(volumes_df.set_index("Volume ID")[["Size (GiB)"]])
        st.divider()
        st.markdown("**Read / write activity — last 3 hours**")
        st.caption("Each point represents a 5-minute CloudWatch period.")
        selected = st.selectbox("Select volume", [v["Volume ID"] for v in volume_rows], key="selected_ebs_volume")
        selected_row = next(v for v in volume_rows if v["Volume ID"] == selected)
        trend = pd.DataFrame(selected_row.get("EBS Trend", []))
        if trend.empty:
            st.info("No activity datapoints were returned for this volume in the last 3 hours. An idle volume may have no datapoints.")
        else:
            left, right = st.columns(2)
            with left:
                st.markdown("**Bytes read / written**")
                st.line_chart(trend.set_index("Time")[["VolumeReadBytes", "VolumeWriteBytes"]])
            with right:
                st.markdown("**Read / write operations**")
                st.line_chart(trend.set_index("Time")[["VolumeReadOps", "VolumeWriteOps"]])
            metrics = st.columns(4)
            for col, label, key in [
                (metrics[0], "Read bytes", "Read Bytes (last 5 min)"),
                (metrics[1], "Write bytes", "Write Bytes (last 5 min)"),
                (metrics[2], "Read ops", "Read Ops (last 5 min)"),
                (metrics[3], "Write ops", "Write Ops (last 5 min)"),
            ]:
                value = selected_row.get(key)
                col.metric(label, "No data" if value is None else f"{value:,}")

elif page == "S3 Buckets":
    st.subheader("S3 Buckets")
    st.caption("Object listing scans only buckets in the configured region and up to 5,000 objects per bucket. It is not the official S3 Storage Lens total.")
    if s3_df.empty:
        st.info("No S3 buckets returned, or bucket-list permission is missing.")
    else:
        st.dataframe(s3_df, hide_index=True, width="stretch")
        same_region = s3_df[s3_df["Region"] == REGION]
        if not same_region.empty:
            st.markdown("**Scanned object size (MiB)**")
            st.bar_chart(same_region.set_index("Bucket")[["Scanned size (MiB)"]])

elif page == "Network":
    st.subheader("EC2 Network")
    st.caption("Most recent available 5-minute CloudWatch period; converted to MiB.")
    if instances_df.empty:
        st.info("No EC2 instances found.")
    else:
        net = instances_df[["Name", "Instance ID", "State", "Network In (MiB)", "Network Out (MiB)"]].copy()
        st.dataframe(net, hide_index=True, width="stretch")
        chart = net.set_index("Name")[["Network In (MiB)", "Network Out (MiB)"]].apply(pd.to_numeric, errors="coerce").dropna(how="all")
        if not chart.empty: st.bar_chart(chart)

elif page == "Alerts & Alarms":
    st.subheader("CloudWatch Alarms")
    if alarms_df.empty: st.info("No CloudWatch metric alarms were returned.")
    else: st.dataframe(alarms_df, hide_index=True, width="stretch")
    st.divider()
    st.markdown("**Dashboard rule alerts**")
    st.write(f"CPU alert threshold: **{CPU_ALERT_LIMIT}%**")
    st.write("Rules include stopped EC2 instances, CPU above threshold, unattached EBS volumes, and CloudWatch alarms in ALARM state.")
    st.caption("Email notifications require SNS topics and CloudWatch alarm actions to be configured in AWS.")

st.markdown("---")
st.caption(f"Last render: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}  •  Auto-refresh: {'ON' if auto_refresh else 'OFF'}  •  Region: {REGION}")
