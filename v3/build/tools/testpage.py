"""test.html: the page without its two opening screens, for the tools here. Not published."""
import pathlib, re
P = pathlib.Path(__file__).resolve().parents[2]; h = (P / 'index.html').read_text()
h = h.replace('<div id="gate" class="screen"', '<div id="gate" hidden class="screen"').replace('<div id="bar" hidden>', '<div id="bar">'); (P / 'test.html').write_text(h); print('test.html', len(h))
