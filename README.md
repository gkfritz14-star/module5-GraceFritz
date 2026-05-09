# HW5 — meeting-time-translator

**Video walkthrough:** ADD_YOUR_VIDEO_LINK_HERE

## What the skill does
Converts a meeting datetime + timezone into a world clock report showing local times across 13 global timezones, flags business-hour conflicts (⚠️/✅), warns about weekends and US holidays, and counts calendar and business days until the meeting.

## Why I chose it
Date/time math is exactly where models fail — DST boundaries, business-day counting, day rollovers across timezones. Python's `zoneinfo` handles all of this correctly and deterministically. The script is genuinely load-bearing, not decorative.

## How to use it
```bash
python3 .agents/skills/meeting-time-translator/scripts/translate_meeting_time.py \
  "2025-09-15 14:00" "America/New_York"

# With specific attendee zones:
python3 .agents/skills/meeting-time-translator/scripts/translate_meeting_time.py \
  "2025-09-15 14:00" "America/New_York" \
  --attendee-zones "Europe/London,Asia/Tokyo,Australia/Sydney"
```

## What the script does
- Parses datetime + IANA timezone using Python's `zoneinfo` (stdlib, no installs needed)
- Converts to each target timezone with correct DST handling
- Flags ⚠️ if local time is before 9am or after 6pm
- Detects +1/-1 day rollovers
- Counts business days, skipping weekends and US federal holidays 2025–2026

## Folder structure

## What worked well
- `zoneinfo` handles DST automatically — no third-party libraries needed
- Fixed-width output makes conflicts easy to scan
- `--attendee-zones` flag lets the agent pass only relevant zones

## Limitations
- US holidays only (2025–2026)
- Business hours fixed at 9–18 everywhere (no regional norms like Middle East Fri–Sat weekend)
- No calendar integration
