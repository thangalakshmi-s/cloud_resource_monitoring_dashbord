import boto3
from datetime import datetime, timedelta, timezone

REGION = "ap-southeast-2"

ec2 = boto3.client("ec2", region_name=REGION)
cloudwatch = boto3.client("cloudwatch", region_name=REGION)


def get_instances():
    response = ec2.describe_instances()
    instances = []

    for reservation in response["Reservations"]:
        for instance in reservation["Instances"]:
            instances.append({
                "InstanceId": instance["InstanceId"],
                "State": instance["State"]["Name"],
                "Type": instance["InstanceType"],
            })

    return instances


def get_cpu(instance_id):
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=30)

    response = cloudwatch.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[
            {"Name": "InstanceId", "Value": instance_id}
        ],
        StartTime=start,
        EndTime=end,
        Period=300,
        Statistics=["Average"],
    )

    points = response["Datapoints"]
    if not points:
        return None

    return sorted(points, key=lambda p: p["Timestamp"])[-1]["Average"]


if __name__ == "__main__":
    for instance in get_instances():
        print(instance)
        if instance["State"] == "running":
            print("CPU %:", get_cpu(instance["InstanceId"]))