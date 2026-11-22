# Writes draw.io (.drawio) files in the black-and-white style of the PSM 1 diagrams:
# system sequence diagrams, activity diagrams, and a small API for free-form diagrams.
# The .drawio files can be opened and edited in draw.io; export_png() turns them into pictures.
import html, os, subprocess

DRAWIO = r'C:\Users\GPC\Tools\drawio\draw.io.exe'
FONT = 'fontFamily=Helvetica;fontSize=11;'


class Diagram:
    def __init__(self):
        self.cells = []
        self.n = 1

    def _id(self):
        self.n += 1
        return f'c{self.n}'

    def vertex(self, x, y, w, h, value='', style=''):
        i = self._id()
        value = value.replace(chr(10), '<br>')
        self.cells.append(f'<mxCell id="{i}" value="{html.escape(value, quote=True)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" as="geometry"/></mxCell>')
        return i

    def edge(self, src=None, dst=None, value='', style='', pts=(), sp=None, tp=None):
        i = self._id()
        value = value.replace(chr(10), '<br>')
        geo = '<mxGeometry relative="1" as="geometry">'
        if sp: geo += f'<mxPoint x="{sp[0]:.0f}" y="{sp[1]:.0f}" as="sourcePoint"/>'
        if tp: geo += f'<mxPoint x="{tp[0]:.0f}" y="{tp[1]:.0f}" as="targetPoint"/>'
        if pts:
            geo += '<Array as="points">' + ''.join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts) + '</Array>'
        geo += '</mxGeometry>'
        s = f' source="{src}"' if src else ''
        t = f' target="{dst}"' if dst else ''
        self.cells.append(f'<mxCell id="{i}" value="{html.escape(value, quote=True)}" style="{style}" edge="1" parent="1"{s}{t}>{geo}</mxCell>')
        return i

    def save(self, path):
        xml = ('<mxfile host="drawio"><diagram name="Page-1" id="p1"><mxGraphModel dx="1000" dy="1000" grid="0" gridSize="10" '
               'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0">'
               '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + ''.join(self.cells) + '</root></mxGraphModel></diagram></mxfile>')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(xml)


def export_png(src, dst, scale=2):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run([DRAWIO, '-x', '-f', 'png', '-s', str(scale), '-b', '12', '-o', dst, src], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ------------------------------------------------------------------ text width estimate
def text_w(s, size=11):
    return max(len(line) for line in s.split('\n')) * size * 0.55


# ------------------------------------------------------------------ sequence diagrams
ACTOR = 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;' + FONT
BOX = 'rounded=0;whiteSpace=wrap;html=1;' + FONT
LIFE = 'endArrow=none;dashed=1;html=1;strokeColor=#000000;'
SYNC = 'html=1;endArrow=block;endFill=1;verticalAlign=bottom;strokeColor=#000000;' + FONT
RET = 'html=1;endArrow=open;endFill=0;dashed=1;verticalAlign=bottom;strokeColor=#000000;' + FONT
SEP = 'shape=line;strokeWidth=1;html=1;strokeColor=#000000;'


def sequence(path, parts, steps, gap=190):
    """parts: [(name, 'actor'|'box')]; steps: ('m', a, b, label) sync, ('r', a, b, label) return,
    ('s', a, label) self call, ('sep', title) scenario separator line, ('note', text) skipped space."""
    dg = Diagram()
    idx = {name: i for i, (name, _) in enumerate(parts)}
    xs = [60 + i * gap for i in range(len(parts))]
    top = 20
    for (name, kind), x in zip(parts, xs):
        if kind == 'actor':
            dg.vertex(x - 15, top, 30, 50, name, ACTOR)
        else:
            dg.vertex(x - 60, top + 10, 120, 40, name, BOX)
    y = top + 100
    width = xs[-1] + 80
    rows = []
    for st in steps:
        kind = st[0]
        if kind == 'sep':
            y += 10
            dg.vertex(10, y, width, 10, '', SEP)
            lw = text_w(st[1]) + 16
            dg.vertex(width / 2 - lw / 2 + 10, y - 4, lw, 18, st[1], 'text;html=1;align=center;verticalAlign=middle;fillColor=#FFFFFF;' + FONT)
            y += 34
            continue
        lab = st[-1]
        lines = lab.count('\n') + 1
        if kind == 's':
            x = xs[idx[st[1]]]
            y += 14 * lines
            dg.edge(value=lab, style=SYNC + 'align=left;spacingLeft=4;', sp=(x, y), tp=(x, y + 22), pts=((x + 40, y), (x + 40, y + 22)))
            y += 40
            continue
        a, b = xs[idx[st[1]]], xs[idx[st[2]]]
        y += 14 * lines + 6
        dg.edge(value=lab, style=SYNC if kind == 'm' else RET, sp=(a, y), tp=(b, y))
        y += 18
    end = y + 30
    for (name, kind), x in zip(parts, xs):
        dg.edge(style=LIFE, sp=(x, top + (78 if kind == 'actor' else 50)), tp=(x, end))
    dg.save(path)


# ------------------------------------------------------------------ activity diagrams
ACT = 'rounded=1;whiteSpace=wrap;html=1;arcSize=20;' + FONT
DEC = 'shape=hexagon;perimeter=hexagonPerimeter2;whiteSpace=wrap;html=1;fixedSize=1;size=20;' + FONT
MERGE = 'rhombus;whiteSpace=wrap;html=1;'
START = 'ellipse;html=1;shape=startState;fillColor=#000000;strokeColor=#000000;'
END = 'ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;'
FLOW = 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor=#000000;' + FONT
AW, AH, VG = 170, 44, 26  # action width/height, vertical gap


def _measure(seq):
    """Width (px) needed by a sequence of activity steps."""
    w = AW
    for st in seq:
        if st[0] == 'if':
            yes, no = st[2], st[3]
            w = max(w, _measure(yes) + _measure(no) + 60, text_w(st[1]) + 60)
    return w


def _layout(dg, seq, cx, y, prev):
    """Lay out steps centred on cx from y; prev = id of the node to connect from (or None).
    Returns (last node id or None if the branch ended, y after)."""
    for st in seq:
        k = st[0]
        if k == 'act':
            h = AH + 14 * max(0, st[1].count('\n'))
            n = dg.vertex(cx - AW / 2, y, AW, h, st[1], ACT)
            if prev: dg.edge(prev, n, style=FLOW)
            prev, y = n, y + h + VG
        elif k == 'start':
            n = dg.vertex(cx - 15, y, 30, 30, '', START)
            prev, y = n, y + 30 + VG
        elif k == 'end':
            n = dg.vertex(cx - 15, y, 30, 30, '', END)
            if prev: dg.edge(prev, n, style=FLOW)
            return None, y + 30 + VG
        elif k == 'if':
            cond, yes, no = st[1], st[2], st[3]
            ylab, nlab = (st[4] if len(st) > 4 else ('Yes', 'No'))
            dw = max(150, text_w(cond) + 50)
            dnode = dg.vertex(cx - dw / 2, y, dw, 36, cond, DEC)
            if prev: dg.edge(prev, dnode, style=FLOW)
            wy, wn = _measure(yes), _measure(no)
            if not yes:   # only a "no" branch: yes continues straight down
                xn = cx + max(dw / 2, AW / 2) + wn / 2 + 30
                yb = y + 36 + VG
                last_no, yn_end = _first_edge(dg, dnode, no, xn, yb, nlab, side='right')
                merge_y = max(yb, yn_end)
                m = dg.vertex(cx - 18, merge_y, 36, 36, '', MERGE)
                dg.edge(dnode, m, ylab, FLOW)
                if last_no: dg.edge(last_no, m, style=FLOW + 'exitX=0.5;exitY=1;entryX=1;entryY=0.5;')
                prev, y = m, merge_y + 36 + VG
                continue
            xy = cx - (wn / 2 + 30) if no else cx
            xn = cx + (wy / 2 + 30)
            yb = y + 36 + VG
            last_y, yy_end = _first_edge(dg, dnode, yes, xy, yb, ylab, side='left' if no else 'down')
            last_n, yn_end = (None, yb)
            if no:
                last_n, yn_end = _first_edge(dg, dnode, no, xn, yb, nlab, side='right')
            ends = [l for l in (last_y, last_n) if l]
            if not ends:
                return None, max(yy_end, yn_end)
            merge_y = max(yy_end, yn_end)
            if len(ends) == 1 and not no:
                prev, y = ends[0], merge_y
                continue
            m = dg.vertex(cx - 18, merge_y, 36, 36, '', MERGE)
            if last_y: dg.edge(last_y, m, style=FLOW + 'exitX=0.5;exitY=1;entryX=0;entryY=0.5;')
            if last_n: dg.edge(last_n, m, style=FLOW + 'exitX=0.5;exitY=1;entryX=1;entryY=0.5;')
            prev, y = m, merge_y + 36 + VG
        elif k == 'loop':   # ('loop', target_label) arrow back is drawn by caller; not used
            pass
    return prev, y


def _first_edge(dg, dnode, seq, x, y, label, side):
    """Lays out a branch and connects its first node to the decision with a labelled edge."""
    mark = len(dg.cells)
    last, yend = _layout(dg, seq, x, y, None)
    # the first vertex created in the branch is the first cell added after `mark`
    first = None
    for c in dg.cells[mark:]:
        if 'vertex="1"' in c:
            first = c.split('id="')[1].split('"')[0]
            break
    if first:
        ex = {'left': 'exitX=0;exitY=0.5;', 'right': 'exitX=1;exitY=0.5;', 'down': 'exitX=0.5;exitY=1;'}[side]
        dg.edge(dnode, first, label, FLOW + ex + 'entryX=0.5;entryY=0;')
    return last, yend


def activity(path, seq):
    dg = Diagram()
    w = _measure(seq)
    _layout(dg, seq, w / 2 + 20, 20, None)
    dg.save(path)
