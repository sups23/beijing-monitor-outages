# When does a second Beijing monitor help reconstruct a PM₂.₅ outage?

This study compares a calibrated donor station with interpolation between the two target readings that bracket a historical outage. Work begins with a coverage audit before model fitting.

## Local setup

The pilot uses Python 3.11.2 and its standard library. From the repository root, use Make, curl and sha256sum to download and verify the public archive.

```sh
make data
```

See [source and attribution](SOURCE.md) and [implementation tasks](IMPLEMENTATION.md).
