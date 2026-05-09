---
name: meeting-time-translator
description: >
  Converts a meeting datetime and source timezone into a world clock report
  showing local times across major global timezones, flags which locations
  fall outside business hours (9 AM–6 PM), notes if the meeting falls on a
  weekend or US holiday, and reports how many calendar and business days away
  the meeting is. Use when a user asks to schedule, check, or share a meeting
  time across multiple timezones, or when they want to know if a proposed time
  works for attendees in different regions.
---

# meeting-time-translator

## When to use this skill
Use this skill whenever the user:
- Asks what time a meeting is in other timezones
- Wants to check whether a meeting time falls inside business hours globally
- Asks how many business days away a meeting is
- Wants to spot scheduling conflicts across regions

## When NOT to use this skill
- The user only needs a single timezone conversion with no conflict analysis
- The user needs calendar invite creation or API integration (out of scope)

## Expected inputs
| Input | Format | Example |
|-------|--------|---------|
| Meeting datetime | `"YYYY-MM-DD HH:MM"` | `"2025-09-15 14:00"` |
| Source timezone | IANA timezone string | `"America/New_York"` |
| Attendee zones *(optional)* | Comma-separated IANA names | `"Europe/London,Asia/Tokyo"` |

If the user provides timezone names informally, convert them:
- "Pacific time" / "PT" → `America/Los_Angeles`
- "Eastern time" / "ET" → `America/New_York`
- "London" / "GMT" → `Europe/London`
- "IST" / "India" → `Asia/Kolkata`
- "Tokyo" / "JST" → `Asia/Tokyo`

## Step-by-step instructions

1. Extract the meeting datetime and source timezone from the user's message.
2. Run the script:
```bash
   python3 scripts/translate_meeting_time.py "YYYY-MM-DD HH:MM" "IANA/Timezone"
```
   Or with specific attendee zones:
```bash
   python3 scripts/translate_meeting_time.py "YYYY-MM-DD HH:MM" "IANA/Timezone" \
     --attendee-zones "Zone/One,Zone/Two"
```
3. Present the script output verbatim. Do not recalculate times yourself.
4. Add a brief prose summary highlighting any ⚠️ conflicts.

## Limitations
- Holiday coverage is US federal holidays 2025–2026 only
- Business hours are fixed at 9–18 everywhere (no regional norms)
- No calendar integration — report only
- Do not attempt timezone math without running the script
