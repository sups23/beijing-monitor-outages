# When does a second Beijing monitor help reconstruct a PM₂.₅ outage?

This study compares a calibrated donor station with interpolation between the two target readings that bracket a historical outage. Work begins with a coverage audit before model fitting.

## Local setup

The pilot uses Python 3.11.2 and its standard library. From the repository root, use Make, curl and sha256sum to download and verify the public archive.

```sh
make data
```

See [source and attribution](SOURCE.md) and [implementation tasks](IMPLEMENTATION.md).

## Coverage audit

```sh
make test coverage
cat build/coverage-2015.csv
```

The 12 stations contain a row for all 105,120 expected station-hours in 2015. Of these, 102,993 report a PM₂.₅ value and 2,127 have a missing concentration. Observed readings range from 8,428 to 8,651 hours per station. The annual counts establish input coverage. Station-pair selection will use January–June alone. Outage reconstruction errors have yet to be evaluated. [Data source](SOURCE.md)
