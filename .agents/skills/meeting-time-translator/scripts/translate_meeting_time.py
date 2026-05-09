#!/usr/bin/env python3
"""
meeting-time-translator: translate_meeting_time.py
"""
import sys
import argparse
from datetime import datetime, date, timedelta
import zoneinfo
from zoneinfo import ZoneInfo

DEFAULT_ZONES = [
    ("America/Los_Angeles", "PT  (Los Angeles)"),
    ("America/Denver",      "MT  (Denver)"),
    ("America/Chicago",     "CT  (Chicago)"),
    ("America/New_York",    "ET  (New York)"),
    ("America/Sao_Paulo",   "BRT (São Paulo)"),
    ("Europe/London",       "GMT (London)"),
    ("Europe/Paris",        "CET (Paris/Berlin)"),
    ("Europe/Istanbul",     "TRT (Istanbul)"),
    ("Asia/Dubai",          "GST (Dubai)"),
    ("Asia/Kolkata",        "IST (Mumbai)"),
    ("Asia/Singapore",      "SGT (Singapore)"),
    ("Asia/Tokyo",          "JST (Tokyo)"),
    ("Australia/Sydney",    "AET (Sydney)"),
]

BUSINESS_START = 9
BUSINESS_END   = 18

US_HOLIDAYS_2025 = {
    date(2025, 1, 1), date(2025, 1, 20), date(2025, 2, 17),
    date(2025, 5, 26), date(2025, 6, 19), date(2025, 7, 4),
    date(2025, 9, 1), date(2025, 10, 13), date(2025, 11, 11),
    date(2025, 11, 27), date(2025, 12, 25),
}
US_HOLIDAYS_2026 = {
    date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16),
    date(2026, 5, 25), date(2026, 6, 19), date(2026, 7, 4),
    date(2026, 9, 7), date(2026, 10, 12), date(2026, 11, 11),
    date(2026, 11, 26), date(2026, 12, 25),
}
US_HOLIDAYS = US_HOLIDAYS_2025 | US_HOLIDAYS_2026


def is_business_day(d):
    return d.weekday() < 5 and d not in US_HOLIDAYS


def count_business_days(start, end):
    if end <= start:
        return 0
    count = 0
    current = start + timedelta(days=1)
    while current <= end:
        if is_business_day(current):
            count += 1
        current += timedelta(days=1)
    return count


def business_hours_status(hour, minute):
    if hour < BUSINESS_START:
        return "⚠️  before business hours"
    elif hour >= BUSINESS_END:
        return "⚠️  after business hours"
    else:
        return "✅ business hours"


def parse_meeting_datetime(dt_string, tz_string):
    try:
        tz = ZoneInfo(tz_string)
    except zoneinfo.ZoneInfoNotFoundError:
        raise ValueError(f"Unknown timezone: '{tz_string}'. Use IANA format, e.g. 'America/New_York'.")

    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %I:%M %p", "%m/%d/%Y %H:%M"):
        try:
            naive = datetime.strptime(dt_string.strip(), fmt)
            return naive.replace(tzinfo=tz)
        except ValueError:
            continue

    raise ValueError(f"Could not parse datetime '{dt_string}'.")


def translate(meeting_dt, attendee_zones):
    today = datetime.now(tz=meeting_dt.tzinfo).date()
    meeting_date = meeting_dt.date()

    cal_days_away = (meeting_date - today).days
    biz_days_away = count_business_days(today, meeting_date)

    if cal_days_away < 0:
        days_label = f"{abs(cal_days_away)} calendar days AGO  ({abs(biz_days_away)} business days ago)"
    elif cal_days_away == 0:
        days_label = "TODAY"
    elif cal_days_away == 1:
        days_label = "TOMORROW"
    else:
        days_label = f"{cal_days_away} calendar days away  ({biz_days_away} business days away)"

    is_biz_day = is_business_day(meeting_date)
    dow = meeting_dt.strftime("%A")

    lines = []
    lines.append("=" * 62)
    lines.append("  MEETING TIME TRANSLATOR")
    lines.append("=" * 62)
    lines.append(f"  Source: {meeting_dt.strftime('%A, %B %-d, %Y at %-I:%M %p')} ({meeting_dt.tzname()})")
    lines.append(f"  When:   {days_label}")
    if not is_biz_day:
        lines.append(f"  ⚠️  NOTE: {dow} is {'a weekend' if meeting_dt.weekday() >= 5 else 'a holiday'}!")
    lines.append("")
    lines.append("  WORLD CLOCK")
    lines.append("  " + "-" * 58)

    warnings = []

    for tz_name, label in attendee_zones:
        try:
            tz = ZoneInfo(tz_name)
        except zoneinfo.ZoneInfoNotFoundError:
            lines.append(f"  {'?':<22}  ⚠️  Unknown timezone: {tz_name}")
            continue

        local = meeting_dt.astimezone(tz)
        time_str = local.strftime("%-I:%M %p")
        day_str  = local.strftime("%a %b %-d")
        status   = business_hours_status(local.hour, local.minute)

        day_diff = (local.date() - meeting_date).days
        if day_diff == 1:
            day_note = " (+1 day)"
        elif day_diff == -1:
            day_note = " (-1 day)"
        else:
            day_note = ""

        line = f"  {label:<22}  {time_str:<9} {day_str}{day_note:<10}  {status}"
        lines.append(line)

        if "⚠️" in status:
            warnings.append(f"{label.strip()}: {time_str}")

    lines.append("  " + "-" * 58)

    if warnings:
        lines.append("")
        lines.append("  CONFLICTS — outside 9am–6pm for:")
        for w in warnings:
            lines.append(f"    • {w}")

    lines.append("")
    lines.append("  Business hours window: 9:00 AM – 6:00 PM local time")
    lines.append("  Holidays counted: US federal holidays (2025–2026)")
    lines.append("=" * 62)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("datetime")
    parser.add_argument("timezone")
    parser.add_argument("--attendee-zones", default="")
    args = parser.parse_args()

    if args.attendee_zones.strip():
        raw = [z.strip() for z in args.attendee_zones.split(",") if z.strip()]
        attendee_zones = [(z, z) for z in raw]
    else:
        attendee_zones = DEFAULT_ZONES

    try:
        meeting_dt = parse_meeting_datetime(args.datetime, args.timezone)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    print(translate(meeting_dt, attendee_zones))


if __name__ == "__main__":
    main()
