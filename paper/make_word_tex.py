import io, re

src = io.open('paper.tex', encoding='utf-8').read()

eq_n, tab_n, fig_n = {}, {}, {}
for i, m in enumerate(re.finditer(r'\\label\{(eq:[^}]+)\}', src), 1):
    eq_n[m.group(1)] = i
for i, m in enumerate(re.finditer(r'\\label\{(tab:[^}]+)\}', src), 1):
    tab_n[m.group(1)] = i
for i, m in enumerate(re.finditer(r'\\label\{(fig:[^}]+)\}', src), 1):
    fig_n[m.group(1)] = i

out = src
bib_n = {}
for i, m in enumerate(re.finditer(r'\\bibitem\{([^}]+)\}', src), 1):
    bib_n[m.group(1)] = i
def cite_repl(m):
    ns = sorted(bib_n[k.strip()] for k in m.group(1).split(','))
    runs = []
    for n in ns:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    s = ','.join(str(a) if a == b else '%d–%d' % (a, b) for a, b in runs)
    return '\\textsuperscript{[%s]}' % s


out = re.sub(r'\\newcommand\{\\upcite\}[^\n]*\n', '', out)
out = re.sub(r'\\upcite\{([^}]+)\}', cite_repl, out)
out = out.replace('\\begin{enumerate}[topsep=3pt, partopsep=0pt, itemsep=0pt, parsep=3pt]',
                  '\\begin{enumerate}')
out = out.replace('{\\centering\\heiti\\fontsize{14}{18}\\selectfont 摘　要\\par}',
                  '摘　要\\par')
out = out.replace('\\noindent{\\heiti 关键词：}', '\\noindent 关键词：')
out = re.sub(r'\\eqref\{([^}]+)\}', lambda m: '(%d)' % eq_n[m.group(1)], out)
out = re.sub(r'\\path\|([^|]+)\|', lambda m: '\\texttt{' + m.group(1) + '}', out)
out = out.replace('\\symbfit{', '\\boldsymbol{')
out = re.sub(r'\\ref\{([^}]+)\}',
             lambda m: str(tab_n.get(m.group(1), fig_n.get(m.group(1), 0))), out)
out = re.sub(r'\\label\{(?:eq|tab|fig):[^}]+\}\n?', '', out)

cn = '一二三四五六七八九十'
sec = sub = subsub = 0
lines = out.split('\n')
res = []
for ln in lines:
    m = re.match(r'\\section\{(.+)\}', ln)
    if m:
        sec += 1; sub = 0; subsub = 0
        ln = '\\section{%s、%s}' % (cn[sec - 1], m.group(1))
    m = re.match(r'\\subsection\{(.+)\}', ln)
    if m:
        sub += 1; subsub = 0
        ln = '\\subsection{%d.%d %s}' % (sec, sub, m.group(1))
    m = re.match(r'\\subsubsection\{(.+)\}', ln)
    if m:
        subsub += 1
        ln = '\\subsubsection{%d.%d.%d %s}' % (sec, sub, subsub, m.group(1))
    res.append(ln)
out = '\n'.join(res)

fig_i = tab_i = 0
# caption pass: track current environment
env = None
res = []
for ln in out.split('\n'):
    if ln.startswith('\\begin{figure}'):
        env = 'figure'
    elif ln.startswith('\\begin{table}'):
        env = 'table'
    elif ln.startswith('\\end{figure}') or ln.startswith('\\end{table}'):
        env = None
    m = re.match(r'\\caption\{(.+)\}', ln)
    if m and env:
        if env == 'figure':
            fig_i += 1
            ln = '\\caption{图%d %s}' % (fig_i, m.group(1))
        else:
            tab_i += 1
            ln = '\\caption{表%d %s}' % (tab_i, m.group(1))
    res.append(ln)
out = '\n'.join(res)

mb = re.search(r'\\begin\{thebibliography\}\{99\}(.*?)\\end\{thebibliography\}', out, re.S)
entries = re.split(r'\\bibitem\{[^}]+\}', mb.group(1))[1:]
bib_paras = ['[%d] %s' % (n, ' '.join(e.replace('\\newline', ' ').split()))
             for n, e in enumerate(entries, 1)]
out = out[:mb.start()] + '\\section*{参考文献}\n\n' + '\n\n'.join(bib_paras) + out[mb.end():]

io.open('paper_word.tex', 'w', encoding='utf-8').write(out)
print('eq/tab/fig counts:', len(eq_n), len(tab_n), len(fig_n))
print('captions numbered: fig', fig_i, 'tab', tab_i)