# NFR-TC05 availability of the online server (supervisor's review): the health endpoint is called at a fixed interval
# for a fixed period, and every answer (status and response time) is recorded. Writes docs/testing/AVAILABILITY_RESULTS.md.
#   python availability.py [minutes] [interval_seconds]
import datetime as dt, os, statistics as st, sys, time, urllib.request

URL = 'https://api-production-9d0c289e.up.railway.app/api/health'
minutes = float(sys.argv[1]) if len(sys.argv) > 1 else 60
step = float(sys.argv[2]) if len(sys.argv) > 2 else 30
HERE = os.path.dirname(os.path.abspath(__file__))
rows, start = [], dt.datetime.now(dt.timezone.utc)
end_at = time.time() + minutes * 60
while time.time() < end_at:
    t0 = time.time()
    try:
        with urllib.request.urlopen(URL, timeout=10) as r:
            ok, code = r.status == 200, r.status
    except Exception as e:  # noqa: BLE001 - any failure counts as "not available"
        ok, code = False, type(e).__name__
    rows.append((ok, code, (time.time() - t0) * 1000))
    time.sleep(max(0, step - (time.time() - t0)))
up = sum(1 for r in rows if r[0])
times = [r[2] for r in rows if r[0]]
md = ['# Availability of the online server (NFR-TC05)', '',
      f'Measured by `docs/testing/availability.py` from {start:%Y-%m-%d %H:%M} UTC for {minutes:.0f} minutes: the health endpoint of the '
      f'online server (Railway) was called every {step:.0f} seconds from the development laptop.', '',
      f'**Result: {up} of {len(rows)} checks answered (availability {100 * up / len(rows):.1f} %).** '
      f'Response time of the answered checks: mean {st.mean(times):.0f} ms, maximum {max(times):.0f} ms.' if times else '**No answer.**', '',
      'The 95 % availability requirement refers to normal operation over a long period; this measurement covers only the period above.']
open(os.path.join(HERE, 'AVAILABILITY_RESULTS.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
