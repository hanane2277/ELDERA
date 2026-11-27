# Draws the PSM 2 Gantt chart (plan) of Appendix A from docs/planning/ELDERA_PSM2_Gantt.xlsx:
#   sheet 1: the formal PSM 2 plan (four Sprints, 1 Oct - 10 Dec 2026)
#   python gantt.py <output folder>
import os, sys, datetime as dt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, '..', 'planning', 'ELDERA_PSM2_Gantt.xlsx')
COLORS = {'SPRINT 1': '#2a78d6', 'SPRINT 2': '#1baf7a', 'SPRINT 3': '#eb6834', 'SPRINT 4': '#6250d6',
          'DOCUMENTATION': '#8a8984', 'SETUP': '#52514e'}


D = lambda m, d: dt.datetime(2026, m, d)


def rows(ws):
    group, out = None, []
    for r in ws.iter_rows(min_row=1, values_only=True):
        no, act, ucs, start, end = r[:5]
        if act is None and isinstance(no, str) and no.strip():
            group = next((k for k in COLORS if no.upper().startswith(k)), None)
            continue
        if isinstance(start, dt.datetime) and isinstance(end, dt.datetime) and no:
            out.append((str(no), act, group, start, end))
    return out


def draw(items, title, path, wrap=60):
    n = len(items)
    fig, ax = plt.subplots(figsize=(10, 0.32 * n + 1.6), dpi=200)
    for i, (no, act, group, s, e) in enumerate(items):
        y = n - 1 - i
        ax.barh(y, (e - s).days + 1, left=mdates.date2num(s), height=0.6, color=COLORS.get(group, '#888888'))
        label = f'{no}  {act}'
        ax.text(-0.01, y, label if len(label) <= wrap else label[:wrap - 1] + '…', transform=ax.get_yaxis_transform(),
                ha='right', va='center', fontsize=6.5)
    ax.set_yticks([])
    start = min(s for *_, s, e in items) - dt.timedelta(days=1)
    end = max(e for *_, s, e in items) + dt.timedelta(days=1)
    ax.set_xlim(mdates.date2num(start), mdates.date2num(end))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.TH) if (end - start).days > 40 else mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
    ax.tick_params(axis='x', labelsize=7)
    ax.grid(axis='x', color='#e6e5e1', linewidth=0.6); ax.set_axisbelow(True)
    for s_ in ('top', 'right', 'left'):
        ax.spines[s_].set_visible(False)
    ax.set_title(title, fontsize=9, loc='left')
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for k, c in COLORS.items() if any(g == k for *_, g, s, e in [(0, 0, it[2], 0, 0) for it in items])]
    labels = [k.title() for k in COLORS if any(it[2] == k for it in items)]
    ax.legend(handles, labels, fontsize=6.5, loc='upper right', frameon=False)
    fig.subplots_adjust(left=0.45, right=0.98, top=1 - 0.5 / (0.32 * n + 1.6), bottom=0.6 / (0.32 * n + 1.6))
    fig.savefig(path); plt.close(fig)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    # the plan of the spreadsheet (1 Oct - 10 Dec) is fitted to the PSM 2 semester dates chosen by the student: 10 Oct - 9 Dec 2026
    a0, a1, b0, b1 = D(10, 1), D(12, 10), D(10, 10), D(12, 9)
    fit = lambda d: b0 + dt.timedelta(days=round((d - a0).days * (b1 - b0).days / (a1 - a0).days))
    plan = [(no, act, g, fit(s), fit(e)) for no, act, g, s, e in rows(wb.worksheets[0])]
    draw(plan, 'PSM 2 plan: four Scrum Sprints, 10 October - 9 December 2026', os.path.join(out, 'gantt_psm2_plan.png'))
    print('saved')
