# Recording guide for the student's own narration: one short recording per scene, named after the scene.
#   python recording_guide.py <out.docx>
import sys
from docx import Document
from docx.shared import Pt, Cm
from script import SCENES

SHOWN = {'title': 'Title slide', 'problem': 'Slide: The Problem', 'survey': 'Slide: survey chart', 'objectives': 'Slide: aim and objectives',
         'scope': 'Slide: four users', 'method': 'Slide: Scrum and technology', 'design': 'Slide: use case and architecture',
         'ai': 'Slide: AI recommendation', 'part2': 'Slide: Part 2', 'results': 'Slide: testing results', 'thanks': 'Slide: thank you'}
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2)
d.styles['Normal'].font.size = Pt(11)
d.add_heading('ELDERA video: recording your narration', 1)
for t in ['Record each scene below as a separate file on your phone (voice recorder) or laptop, in a quiet room, holding the '
          'phone about 20 cm from your mouth.',
          'Name each file exactly as in the first column, e.g. s01.m4a, a05.m4a (m4a, mp3 or wav are all fine), and put all the '
          'files in the folder FYP2_documents/video/voice.',
          'Speak calmly. Pauses at the start and end do not matter; they are cut automatically. If you make a mistake, just '
          'record that scene again.',
          'The video adjusts itself to your speed: each slide or app scene stays on screen as long as your recording lasts.',
          'Watch ELDERA_Video.mp4 first to see what is on screen during each scene.']:
    d.add_paragraph(t, style='List Bullet')
t = d.add_table(rows=1, cols=3); t.style = 'Table Grid'
for c, h in zip(t.rows[0].cells, ['File name', 'On screen', 'What to say']):
    c.text = h; c.paragraphs[0].runs[0].bold = True
for sid, kind, visual, text in SCENES:
    r = t.add_row().cells
    r[0].text = f'{sid}.m4a'; r[1].text = SHOWN.get(visual, 'App: ' + visual.replace('_', ' ')); r[2].text = text
for row in t.rows:
    for c, w in zip(row.cells, (Cm(2.3), Cm(3.4), Cm(11.3))):
        c.width = w
d.save(sys.argv[1]); print('saved', len(SCENES), 'scenes')
