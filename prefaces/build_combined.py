import sys, os, re, glob
sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.environ.get('DICT', 'wil')
# Both WIL and YAT source language is English -> consolidated source-language file uses .en tag.
# (suffix, outfile, doc title, page-word, src-word)
LANGS = {
  'src': ('.md',    f'{CODE}pref_all.en.md', 'Front matter — complete (English, source)', 'Page',     'Source (scan)'),
  'ru':  ('.ru.md', f'{CODE}pref_all.ru.md', 'Предварительные материалы — полностью (русский)', 'Страница', 'Источник (скан)'),
}
def split(text):  # drop opening YAML block + first H1; return (meta, body)
    meta={}; L=text.splitlines(); i=0
    start=0
    if L and re.fullmatch(r'_Created: .+ · Last updated: .+_', L[0].strip()):
        start=1
        while start<len(L) and not L[start].strip(): start+=1
    if start<len(L) and L[start].strip()=='---':
        i=start+1
        while i<len(L) and L[i].strip()!='---':
            m=re.match(r'\s*([A-Za-z_]+):\s*(.*)$', L[i])
            if m: meta[m.group(1)]=m.group(2).strip()
            i+=1
        if start and (i==len(L) or not meta):
            return {}, text.rstrip()
        i+=1
    while i<len(L) and not L[i].strip(): i+=1
    if i<len(L) and L[i].lstrip().startswith('# '): i+=1
    while i<len(L) and not L[i].strip(): i+=1
    return meta, '\n'.join(L[i:]).rstrip()
def slug(s):
    s=re.sub(r'[^\w\s-]','',s.lower(),flags=re.UNICODE); return re.sub(r'\s+','-',s.strip())
pages = sorted(glob.glob(os.path.join(HERE, f'{CODE}[0-9][0-9].md')))
for lang,(suf,outname,title,pw,srcw) in LANGS.items():
    out=[f'# {title}\n', f'Per-page files: `{CODE}NN{suf}`. Index: [README.md](README.md).\n', '## Contents\n']
    body=[]
    for de in pages:
        nn=re.search(r'(\d\d)\.md$', de).group(1)
        src=de[:-3]+suf if suf!='.md' else de
        if not os.path.exists(src): continue
        meta,txt=split(open(src,encoding='utf-8').read())
        h=f'{pw} {nn} — {meta.get("source_page","")} (vol. {meta.get("volume","?")})'
        out.append(f'- [{h}](#{slug(h)})')
        txt=re.sub(r'(?m)^(#{1,5})(\s)', r'#\1\2', txt)
        body.append(f'\n---\n\n## {h}\n\n<sub>{srcw}: [{meta.get("source_scan","")}]({meta.get("source_url","")})</sub>\n\n{txt}\n')
    open(os.path.join(HERE,outname),'w',encoding='utf-8').write('\n'.join(out+body).rstrip()+'\n')
    print('wrote', outname)
