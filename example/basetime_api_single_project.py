"""Example usage to request project information to the Basetime API and then all the measurements for a single project."""

import matplotlib.pyplot as plt
import natsort
import numpy as np
import requests

from baec.measurements.io.basetime.api import (
    get_data_from_basetime_api,
    get_projects_from_basetime_api,
)
from baec.measurements.io.basetime.conversion import measurements_from_basetime_response
from baec.measurements.measured_settlement_series import MeasuredSettlementSeries

# Create session
session = requests.Session()

# Get projects from the Basetime API
projects_data = get_projects_from_basetime_api(session=session)

# Print the projects data
print(projects_data)

# Get the point_names for a specific project
project_name = "8446 Eli Lilly"
if project_name not in projects_data:
    raise ValueError(
        f"Project '{project_name}' not found in the Basetime API response."
    )
point_names = natsort.natsorted(projects_data[project_name])

# Get all the measurement data for each point in the project
measured_settlements_per_point = {}
rod_measurements_per_point = {}
for point_name in point_names:
    # Request measurement data to the from the Basetime API get-data endpoint
    response_data = get_data_from_basetime_api(
        project_name=project_name, point_name=point_name, session=session
    )

    # Convert the API response to rod measurements
    rod_measurements = measurements_from_basetime_response(response_data=response_data)

    # Create a measured settlement series from the rod measurements
    measured_settlements = MeasuredSettlementSeries(series=rod_measurements)

    # Store the rod series and the measured settlement series for the current point
    rod_measurements_per_point[point_name] = rod_measurements
    measured_settlements_per_point[point_name] = measured_settlements


# Define markers
markers = [
    "o",
    "s",
    "D",
    "^",
    "v",
    "<",
    ">",
    "p",
    "*",
    "h",
    "H",
    "+",
    "x",
    "d",
    "|",
    "_",
]

# Plot ground plate measurements (rod_bottom_z) for all points
fig = plt.figure(figsize=(12, 6), constrained_layout=True)
gs = fig.add_gridspec(2, 1, height_ratios=[5, 1])

ax = fig.add_subplot(gs[0])
legend_ax = fig.add_subplot(gs[1])
legend_ax.set_axis_off()

ax.set_title("Ground Plate Heights for project: " + project_name)

for i, (point_name, rod_measurements) in enumerate(rod_measurements_per_point.items()):
    datetime_values = []
    rod_bottom_z_values = []
    for rm in rod_measurements.measurements:
        if not np.isnan(rm.rod_bottom_z) and rm.rod_bottom_z is not None:
            datetime_values.append(rm.date_time)
            rod_bottom_z_values.append(rm.rod_bottom_z)

    ax.plot(
        datetime_values,
        rod_bottom_z_values,
        label=point_name,
        marker=markers[i // 10],
        markersize=4,
        linestyle="--",
        linewidth=0.7,
    )
ax.set_xlabel("Date Time")
ax.set_ylabel("Ground plate height (i.e. rod bottom) [m NAP]")
ax.grid()

handles, labels = ax.get_legend_handles_labels()
legend_ax.legend(handles, labels, title="Points", ncol=10, loc="center")
plt.show()

# Plot the measured settlements for all points
fig = plt.figure(figsize=(12, 6), constrained_layout=True)
gs = fig.add_gridspec(2, 1, height_ratios=[5, 1])

ax = fig.add_subplot(gs[0])
legend_ax = fig.add_subplot(gs[1])
legend_ax.set_axis_off()

ax.set_title("Settlements w.r.t first for project: " + project_name)

for i, (point_name, measured_settlements) in enumerate(
    measured_settlements_per_point.items()
):
    datetime_values = []
    settlement_values = []
    for ms in measured_settlements.items:
        if not np.isnan(ms.settlement) and ms.settlement is not None:
            datetime_values.append(ms.date_time)
            settlement_values.append(ms.settlement)
    ax.plot(
        datetime_values,
        settlement_values,
        label=point_name,
        marker=markers[i // 10],
        markersize=4,
        linestyle="--",
        linewidth=0.7,
    )
ax.invert_yaxis()
ax.set_xlabel("Date Time")
ax.set_ylabel("Settlement [m]")
ax.grid()

handles, labels = ax.get_legend_handles_labels()
legend_ax.legend(handles, labels, title="Points", ncol=10, loc="center")

plt.show()
