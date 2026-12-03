def analyze_resource(row):
    alerts = []

    # CPU check
    if row["cpu_usage"] > 80:
        alerts.append("HIGH CPU USAGE")
    elif row["cpu_usage"] > 60:
        alerts.append("CPU WARNING")

    # Storage check
    if row["storage_usage"] > 80:
        alerts.append("HIGH STORAGE USAGE")

    # Resource status check
    if row["status"] == "STOPPED":
        alerts.append("RESOURCE STOPPED")

    if alerts:
        usage_status = "ALERT"
    else:
        usage_status = "NORMAL"

    return usage_status, ", ".join(alerts)