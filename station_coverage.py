"""Audit one calendar year of hourly Beijing PM2.5 station records."""

import argparse
import csv
import io
import math
import re
import sys
from datetime import datetime, timedelta
from pathlib import PurePosixPath
from zipfile import ZipFile

STATION_ARCHIVE = "PRSA2017_Data_20130301-20170228.zip"
STATION_FILE = re.compile(r"PRSA_Data_(\w+)_20130301-20170228\.csv")
ABSENT = object()
HOUR = timedelta(hours=1)


def read_hours(stream, station, year):
    start = datetime(year, 1, 1)
    expected = (datetime(year + 1, 1, 1) - start).days * 24
    hours = [ABSENT] * expected
    reader = csv.DictReader(stream)
    required = {"station", "year", "month", "day", "hour", "PM2.5"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError(f"{station}: required columns missing")
    for row in reader:
        try:
            if int(row["year"]) != year:
                continue
            if row["station"] != station:
                raise ValueError("row station differs from filename")
            timestamp = datetime(year, int(row["month"]), int(row["day"]), int(row["hour"]))
            slot = (timestamp - start) // HOUR
            if hours[slot] is not ABSENT:
                raise ValueError(f"duplicate station-hour {timestamp}")
            token = row["PM2.5"].strip()
            value = None if token == "NA" else float(token)
            if value is not None and not math.isfinite(value):
                raise ValueError("nonfinite concentration")
            hours[slot] = value
        except (TypeError, ValueError) as error:
            raise ValueError(f"{station}, row {reader.line_num}: {error}") from error

    return hours


def summarize_hours(hours, station, year):
    expected = len(hours)
    absent = hours.count(ABSENT)
    missing = hours.count(None)
    return {
        "station": station,
        "year": year,
        "expected_hours": expected,
        "observed_hours": expected - absent - missing,
        "reported_missing_hours": missing,
        "absent_row_hours": absent,
        "observed_zero_hours": hours.count(0.0),
    }


def summarize_station(stream, station, year):
    return summarize_hours(read_hours(stream, station, year), station, year)


def load_year(path, year):
    with ZipFile(path) as outer:
        with ZipFile(io.BytesIO(outer.read(STATION_ARCHIVE))) as archive:
            stations = {}
            for member in archive.infolist():
                match = STATION_FILE.fullmatch(PurePosixPath(member.filename).name)
                if not match:
                    continue
                station = match.group(1)
                if station in stations:
                    raise ValueError(f"duplicate file for {station}")
                with archive.open(member) as raw, io.TextIOWrapper(raw, newline="") as stream:
                    stations[station] = read_hours(stream, station, year)
            if len(stations) != 12:
                raise ValueError(f"expected 12 station files, found {len(stations)}")
            return stations


def audit(path, year):
    stations = load_year(path, year)
    return [summarize_hours(stations[name], name, year) for name in sorted(stations)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--year", type=int, default=2015, choices=(2014, 2015, 2016))
    args = parser.parse_args()
    rows = audit(args.archive, args.year)
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
