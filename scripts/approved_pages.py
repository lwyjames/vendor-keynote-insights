#!/usr/bin/env python3
"""Bind a register to an approved whole-deck page map. Observe static outputs offline."""
import argparse
import hashlib
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def inventory(slides, key='id'):
    result = [{'id':s[key], 'title':s['title']} for s in slides]
    require(result and len({x['id'] for x in result}) == len(result)
            and all(isinstance(v,str) and v.strip() for x in result for v in x.values()),
            '缺少可用页面或页面重复')
    return result


def signature(order):
    return hashlib.sha256(json.dumps(order, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def derive(manifest, page_map):
    require(isinstance(page_map,dict) and page_map.get('schema')=='approved-map/1',
            '旧版或未知格式页表。请用配套内容统筹从已确认整稿重新生成页表，保留原始证据。')
    require(page_map.get('approved_full') is True,
            '需从已确认整稿派生页表，选页或草稿不能交付')
    source = manifest.read_bytes()
    require(hashlib.sha256(source).hexdigest() == page_map['manifest_sha256'],
            '主稿已改版，请重新核准并从本版派生页表')
    pages = page_map['slides']
    order = inventory(pages,'slide_id')
    require([s['page'] for s in pages] == list(range(1,len(pages)+1))
            and all(x['order'] < y['order'] for x,y in zip(pages,pages[1:])), '页表顺序异常')
    # Cross-check the actual active headings even if a derivative page map was edited.
    text = source.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
    headings = re.findall(r'(?m)^## ([A-Z][A-Z0-9-]+)｜([^\n]+)\s*?\n\s*?[\x60]{3}yaml\n(.*?)\n[\x60]{3}',text,re.S)
    def field(meta,key):
        hit = re.search(r'(?m)^'+key+r':[ \t]*([^\n]+)$',meta)
        return hit[1].strip().strip('"').strip("'") if hit else ''
    front = text.split('\n---\n',1)[0]
    require(field(front,'status')=='approved' and field(front,'project_id')==page_map['project_id'],
            '主稿没有整稿批准或项目不一致')
    kind = field(front,'document_type')
    require(kind in ('storyboard_manifest', 'launch_master'), '无法识别主文档类型')
    revision = field(front, 'storyboard_version' if kind=='storyboard_manifest' else 'revision')
    require(bool(revision) and str(page_map.get('revision','')) == revision,
            '页表修订与主稿不符，请从获批主稿重新生成页表')
    observed = sorted((int(field(meta,'order')),sid,title.strip()) for sid,title,meta in headings
                      if field(meta,'status')!='deprecated')
    require(observed == [(s['order'],s['slide_id'],s['title']) for s in pages],
            '派生页表与实际主稿的页面、标题或顺序不一致')
    pin = {k:page_map[k] for k in ('schema','project_id','revision','manifest_sha256')}
    pin['inventory_sha256'] = signature(order)
    return order,pin


def sync(data, manifest, page_map):
    order,pin = derive(manifest,page_map)
    slides = data.get('slides',[])
    old = {s['id']:s for s in slides}
    require(len(old) == len(slides), '登记表页面重复')
    removed = set(old) - {x['id'] for x in order}
    require(not removed, '停用或改名页面须先迁移其证据，未删除 '+str(sorted(removed)))
    before = data.get('approval_pin',{})
    require(not before or before.get('project_id') == pin['project_id'], '不能把另一项目的证据绑定到本稿')
    data['slides'] = [{**old.get(s['id'],{}),**s} for s in order]
    for i,s in enumerate(data['slides']):
        if 'order' in s:
            s['order']=page_map['slides'][i]['order']
        if 'page' in s:
            s['page']=i+1
    if before != pin:
        for a in data.get('artifacts',[]):
            a['visual_review']='pending'
        if data.get('site'):
            data['site']['verified']=False
    data['approval_pin']=pin
    return data


def binding(data, base):
    pin = data.get('approval_pin') or {}
    require(pin.get('schema') == 'approved-map/1' and pin.get('project_id'),
            '缺少获批主稿依据，运行 approved_pages.py sync')
    require(digest(base/data['manifest']) == pin['manifest_sha256'], '获批主稿与登记表不再是同一版')
    require(signature(inventory(data['slides']))==pin['inventory_sha256'], '当前页序、标题或页面身份已偏离获批主稿')
    return pin['manifest_sha256']


def norm(t):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',t))


def html_pages(raw):
    from lxml import html
    doc = html.fromstring(raw.decode('utf-8-sig'), parser=html.HTMLParser(no_network=True))
    for x in doc.xpath('//script|//style|//template|//noscript|//*[@hidden]'):
        x.drop_tree()
    nodes = doc.xpath('//*[@data-storyboard-id]')
    require(nodes,'无法独立读取 HTML 页标识，请另作独立观察并记录范围')
    observed = []
    for i,x in enumerate(nodes,1):
        h=x.xpath('.//h1|.//h2|.//*[@data-slide-title]')
        require(h,'HTML 第 %d 页缺少可读标题'%i)
        title=h[0].text_content().strip()
        split=x.xpath('.//*[contains(concat(" ", normalize-space(@class), " "), " cover-title ")]')
        if split and split[0] != h[0]:
            title+='：'+split[0].text_content().strip()
        observed.append(dict(id=x.get('data-storyboard-id'),title=title))
    return inventory(observed)


def compare(actual,expected):
    require(len(actual)==len(expected),'成品页数与获批主稿不一致')
    for i,(a,b) in enumerate(zip(actual,expected),1):
        require(a['id']==b['id'] and norm(a['title'])==norm(b['title']),
                '成品第 %d 页的身份、顺序或标题不符'%i)


def observe(path, fmt, expected):
    if fmt=='html':
        compare(html_pages(path.read_bytes()),expected)
        return 'HTML 标题元素和页面 ID'
    if fmt=='zip':
        with ZipFile(path) as z:
            matches=[n for n in z.infolist() if not n.is_dir() and Path(n.filename).name=='index.html']
            require(len(matches)==1 and matches[0].file_size <= 128*1024*1024, '无法唯一读取 ZIP 中的 HTML 入口')
            compare(html_pages(z.read(matches[0])), expected)
        return '离线包入口的标题元素和页面 ID'
    if fmt=='pdf':
        import fitz
        with fitz.open(path) as pdf:
            require(len(pdf)==len(expected),'PDF 页数不符')
            for i,(page,row) in enumerate(zip(pdf,expected),1):
                lines=[norm(x) for x in page.get_text().splitlines() if norm(x)]
                require(any(''.join(lines[k:k+n])==norm(row['title'])
                            for k in range(min(5,len(lines))) for n in range(1,5)),
                        'PDF 第 %d 页未独立匹配到标题，需目验页首或转曲字'%i)
        return 'PDF 页数和各页首部标题候选，不证明隐藏页 ID 或视觉效果'
    if fmt=='pptx':
        from pptx import Presentation
        slides=Presentation(str(path)).slides
        require(len(slides)==len(expected),'PPTX 页数不符')
        for i,(slide,row) in enumerate(zip(slides,expected),1):
            notes=slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
            ids=re.findall(r'(?m)^STORYBOARD_ID:[ \t]*([A-Z0-9-]+)[ \t]*$',notes.text if notes else '')
            require(ids==[row['id']],'PPTX 第 %d 页备注 ID 不符'%i)
            title=slide.shapes.title
            candidates=[title] if title is not None else [s for s in slide.shapes if s.has_text_frame]
            require(any(norm(s.text)==norm(row['title']) for s in candidates),
                    'PPTX 第 %d 页标题未匹配'%i)
        return 'PPTX 备注 ID 和标题文本候选'
    raise ValueError('不支持的成品格式')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_subparsers(dest='cmd',required=True)
    s=modes.add_parser('sync')
    s.add_argument('register',type=Path)
    s.add_argument('pages',type=Path)
    s.add_argument('--apply',action='store_true',help='Update the existing register only')
    t=modes.add_parser('compare')
    t.add_argument('manifest',type=Path)
    t.add_argument('pages',type=Path)
    t.add_argument('artifact',type=Path)
    a=p.parse_args()
    try:
        page_map=json.loads(a.pages.read_text(encoding='utf-8-sig'))
        if a.cmd=='sync':
            old=a.register.read_bytes()
            data=json.loads(old.decode('utf-8-sig'))
            manifest=a.register.resolve().parent/data['manifest']
            require(not manifest.samefile(a.register) and not a.pages.samefile(a.register),'登记表与输入必须分离')
            data=sync(data,manifest,page_map)
            if a.apply:
                temp=None
                try:
                    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=a.register.parent,delete=False) as f:
                        temp=Path(f.name)
                        json.dump(data,f,indent=2,ensure_ascii=False)
                        f.write('\n')
                    require(old==a.register.read_bytes(),'登记表已变化，请重新核对')
                    binding(data,a.register.resolve().parent)
                    os.replace(temp,a.register)
                finally:
                    if temp and temp.exists():
                        temp.unlink()
            print('已更新登记表' if a.apply else '仅预检，未写入',len(data['slides']))
        else:
            items,stamp=derive(a.manifest,page_map)
            result=observe(a.artifact,a.artifact.suffix[1:].lower(),items)
            print(stamp['project_id'],len(items),result)
    except (ValueError,OSError,TypeError,AttributeError,KeyError,IndexError,RuntimeError,BadZipFile,ImportError) as exc:
        p.error(str(exc))


if __name__=='__main__':
    main()
