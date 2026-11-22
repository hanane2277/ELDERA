# Reads database/init/01_schema.sql: tables, columns (type, null, default, comment), primary, unique and foreign keys.
import os, re

SQL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'database', 'init', '01_schema.sql')


def tables():
    text = open(SQL, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'CREATE TABLE (\w+) \((.*?)\n\)\s*(?:ENGINE[^;]*)?;', text, re.S):
        name, body = m.group(1), m.group(2)
        cols, pk, fks, uniq = [], [], {}, set()
        merged = []
        for line in body.split('\n'):
            if merged and line.strip().startswith(('NOT NULL', 'NULL', 'DEFAULT')):
                merged[-1] += ' ' + line.strip()      # continuation of the previous column
            else:
                merged.append(line)
        for line in merged:
            raw = line.strip()
            if not raw or raw.startswith('--'):
                continue
            code, _, comment = raw.partition('--')
            code = code.strip().rstrip(',')
            if code.startswith('PRIMARY KEY'):
                pk = re.findall(r'\w+', code.split('(', 1)[1]); continue
            if code.startswith('UNIQUE KEY'):
                cs = re.findall(r'\w+', code.split('(', 1)[1])
                if len(cs) == 1: uniq.add(cs[0])
                continue
            if code.startswith('CONSTRAINT') and 'FOREIGN KEY' in code:
                fm = re.search(r'FOREIGN KEY \((\w+)\)\s+REFERENCES (\w+) \((\w+)\)', code)
                fks[fm.group(1)] = (fm.group(2), fm.group(3)); continue
            if code.startswith(('CONSTRAINT', 'CHECK', 'KEY', 'INDEX')):
                continue
            cm = re.match(r'(\w+)\s+([A-Z]+(?:\([^)]*\))?(?:\s+UNSIGNED)?)(.*)', code)
            if not cm:
                continue
            col, typ, rest = cm.groups()
            cols.append({'name': col, 'type': typ.replace("'", ''), 'null': 'NOT NULL' not in rest,
                         'default': (re.search(r"DEFAULT\s+('[^']*'|\S+(?:\s+ON UPDATE \S+)?)", rest) or [None, None])[1],
                         'auto': 'AUTO_INCREMENT' in rest, 'comment': comment.strip()})
        for c in cols:
            c['pk'] = c['name'] in pk
            c['fk'] = fks.get(c['name'])
            c['unique'] = c['name'] in uniq
        out[name] = {'columns': cols, 'pk': pk, 'fks': fks}
    return out


if __name__ == '__main__':
    for t, d in tables().items():
        print(t, len(d['columns']), list(d['fks']))
