import pandas as pd


def get_sample_resources():
    data = [
        {
            "resource_name": "Web-Server-01",
            "resource_type": "Compute",
            "status": "RUNNING",
            "cpu_usage": 42,
            "storage_usage": 55,
            "network_usage": 30
        },
        {
            "resource_name": "App-Server-01",
            "resource_type": "Compute",
            "status": "RUNNING",
            "cpu_usage": 87,
            "storage_usage": 72,
            "network_usage": 65
        },
        {
            "resource_name": "Database-01",
            "resource_type": "Database",
            "status": "RUNNING",
            "cpu_usage": 64,
            "storage_usage": 91,
            "network_usage": 48
        },
        {
            "resource_name": "Backup-Server",
            "resource_type": "Compute",
            "status": "STOPPED",
            "cpu_usage": 0,
            "storage_usage": 35,
            "network_usage": 0
        }
    ]

    return pd.DataFrame(data)