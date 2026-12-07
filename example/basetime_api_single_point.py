"""Example usage to get measurements for a single point from the Basetime API and convert it to measured settlement series."""

import matplotlib.pyplot as plt

from baec.measurements.io.basetime.api import get_data_from_basetime_api
from baec.measurements.io.basetime.conversion import measurements_from_basetime_response
from baec.measurements.measured_settlement_series import MeasuredSettlementSeries

# Request measurement data to the from the Basetime API get-data endpoint
response_data = get_data_from_basetime_api(
    project_name="8446 Eli Lilly", point_name="ZB01"
)

# Convert the API response to rod measurements
rod_measurements = measurements_from_basetime_response(response_data=response_data)

# Create a measured settlement series from the rod measurements
measured_settlements = MeasuredSettlementSeries(series=rod_measurements)

# Plot absolute rod measurements
rod_measurements.plot_xyz_time()
plt.show()

# Plot derived measured settlements
fig = measured_settlements.plot_fill_settlement_time(log_time=False)
fig.axes[1].set_ylim(0.1, -0.1)
plt.show()
