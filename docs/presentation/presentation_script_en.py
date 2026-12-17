# English version of the presentation script. It runs presentation_guide.py with every Persian text replaced by its
# English translation from script_en.json, left to right and in Calibri, so the two versions never drift apart.
#   python presentation_script_en.py <out.docx>
import ast
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, 'presentation_guide.py')
EN = json.load(open(os.path.join(HERE, 'script_en.json'), encoding='utf-8'))
PERSIAN = re.compile('[\u0600-\u06FF]')


class ToEnglish(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str) and PERSIAN.search(node.value):
            if node.value not in EN:
                raise SystemExit(f'No English text in script_en.json for: {node.value[:60]}')
            return ast.copy_location(ast.Constant(EN[node.value]), node)
        if node.value == 'Tahoma':
            return ast.copy_location(ast.Constant('Calibri'), node)
        return node

    def visit_FunctionDef(self, node):
        if node.name == 'rtl':  # paragraphs stay left to right
            node.body = ast.parse('return p').body
        return self.generic_visit(node)

    def visit_Expr(self, node):
        if 'bidiVisual' in ast.unparse(node):  # tables stay left to right
            return None
        return self.generic_visit(node)


tree = ast.fix_missing_locations(ToEnglish().visit(ast.parse(open(SOURCE, encoding='utf-8').read())))
exec(compile(tree, SOURCE, 'exec'), {'__file__': SOURCE, '__name__': '__main__'})
