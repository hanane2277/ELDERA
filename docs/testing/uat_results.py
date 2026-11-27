# UAT analysis: task success and System Usability Scale (SUS) from the Google Form responses (CSV export).
# The CSV holds the participants' names, so it is NOT kept in the repository; participants are re-coded P1..Pn
# in the order of their answers.
#   python uat_results.py "<ELDERA – UAT responses - Form Responses 1.csv>" [UAT_RESULTS.md]
import csv, os, statistics as st, sys

GROUPS = ('Elderly user', 'Family member', 'Caregiver')
TASKS = list(range(5, 15)) + list(range(16, 23)) + list(range(24, 28))
SUS = range(29, 39)
PART_B = {39: 'B1 Text and buttons large and clear', 40: 'B2 Pictures, icons and speaker helped',
          41: 'B3 Feel safer with SOS and family alerts', 42: 'B4 Wellbeing score easy to understand'}


def sus_score(r):
    v = [int(r[c]) for c in SUS]
    return 2.5 * (sum(v[i] - 1 for i in range(0, 10, 2)) + sum(5 - v[i] for i in range(1, 10, 2)))


def load(path):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    head, data = rows[0], rows[1:]
    people = []
    for i, r in enumerate(data, 1):
        tasks = {}
        for c in TASKS:
            if r[c].strip():
                tid = head[c].split('[')[1].split()[0]
                tasks[tid] = r[c].strip()[0]          # S, H or F
        people.append({'code': f'P{i}', 'group': r[2], 'age': r[3], 'tasks': tasks, 'sus': sus_score(r),
                       'b': {k: int(r[k]) for k in PART_B if r[k].strip()}})
    return head, people


def analyse(people):
    out = {}
    allt = [x for p in people for x in p['tasks'].values()]
    out['tasks'] = {k: allt.count(k) for k in 'SHF'}
    out['n_tasks'] = len(allt)
    s = [p['sus'] for p in people]
    out['sus'] = dict(mean=st.mean(s), median=st.median(s), sd=st.stdev(s), min=min(s), max=max(s))
    out['groups'] = {}
    for g in GROUPS:
        gp = [p for p in people if p['group'] == g]
        gt = [x for p in gp for x in p['tasks'].values()]
        out['groups'][g] = dict(n=len(gp), S=gt.count('S'), H=gt.count('H'), F=gt.count('F'), tasks=len(gt),
                                sus=st.mean(p['sus'] for p in gp))
    per = {}
    for p in people:
        for t, v in p['tasks'].items():
            per.setdefault(t, {'S': 0, 'H': 0, 'F': 0})[v] += 1
    out['per_task'] = per
    out['b'] = {k: st.mean(p['b'][k] for p in people if k in p['b']) for k in PART_B}
    return out


def markdown(people, a, src):
    L = ['# User Acceptance Testing (UAT): results', '',
         f'Computed by `docs/testing/uat_results.py` from the Google Form export ({os.path.basename(src)}). '
         'Participants are re-coded P1 to Pn in the order of their answers; names are not kept.', '',
         f"**{len(people)} participants**: " + ', '.join(f"{a['groups'][g]['n']} {g.lower()}s" for g in GROUPS) + '.', '',
         '## Task results', '',
         f"{a['n_tasks']} tasks: **{a['tasks']['S']} done without help ({100 * a['tasks']['S'] / a['n_tasks']:.1f} %)**, "
         f"{a['tasks']['H']} with a hint, {a['tasks']['F']} not done.", '',
         '| Group | Participants | Tasks | Without help (S) | With a hint (H) | Not done (F) | Mean SUS |', '|---|---|---|---|---|---|---|']
    for g in GROUPS:
        x = a['groups'][g]
        L.append(f"| {g} | {x['n']} | {x['tasks']} | {x['S']} ({100 * x['S'] / x['tasks']:.1f} %) | {x['H']} | {x['F']} | {x['sus']:.1f} |")
    L += ['', '| Task | S | H | F |', '|---|---|---|---|']
    for t in sorted(a['per_task'], key=lambda t: ('EFCR'.index(t[0]), t)):
        v = a['per_task'][t]; L.append(f"| {t} | {v['S']} | {v['H']} | {v['F']} |")
    s = a['sus']
    L += ['', '## System Usability Scale', '',
          f"Mean **{s['mean']:.1f}**, median {s['median']:.1f}, standard deviation {s['sd']:.1f}, lowest {s['min']:.1f}, highest {s['max']:.1f}.", '',
          '| Participant | Group | Age range | Tasks S/H/F | SUS |', '|---|---|---|---|---|']
    for p in people:
        t = list(p['tasks'].values())
        L.append(f"| {p['code']} | {p['group']} | {p['age']} | {t.count('S')}/{t.count('H')}/{t.count('F')} | {p['sus']:.1f} |")
    L += ['', '## ELDERA questions (1 = strongly disagree, 5 = strongly agree)', '', '| Question | Mean |', '|---|---|']
    L += [f'| {PART_B[k]} | {v:.2f} |' for k, v in a['b'].items()]
    ok1 = a['tasks']['S'] / a['n_tasks'] >= 0.8
    ok2 = s['mean'] >= 68
    L += ['', '## Acceptance criteria', '',
          f"- At least 80 % of tasks without help: {100 * a['tasks']['S'] / a['n_tasks']:.1f} % → **{'met' if ok1 else 'not met'}**",
          f"- Mean SUS ≥ 68: {s['mean']:.1f} → **{'met' if ok2 else 'not met'}**",
          f"- Every task done by at least one participant: **{'met' if all(v['S'] + v['H'] for v in a['per_task'].values()) else 'not met'}**"]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    src = sys.argv[1]
    _, people = load(src)
    a = analyse(people)
    md = markdown(people, a, src)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'UAT_RESULTS.md')
    open(out, 'w', encoding='utf-8').write(md)
    print(md)
