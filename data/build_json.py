# -*- coding: utf-8 -*-
"""合并原始数据 + 即时内容 -> 重构窗口/标签 -> 生成 explorations.json v2"""
import json
from pathlib import Path
from collections import Counter
import raw_wenyi, raw_xueshu, raw_dongshou, raw_shenti, raw_xiaoshi, add_instant, add_more, add_curation

# ============ 窗口 = 内容形态（先定窗口，再按形态归类）============
# 不是简单换名字：每个窗口代表一种「度过这一格的方式」，卡片按形态归位。
WINDOW_DEFS = [
    ('随手翻','全池盲盒','不设方向，从全部探索点里随机抽'),
    ('读一段','安静地读','有完整原文内嵌：诗 / 小说片段 / 思想原文，点开就能读'),
    ('看一眼','给眼睛看的','电影 / 名画 / 旅行地 / 影像，点开就知道看哪部、去哪找、看什么'),
    ('做点事','亲手去试','手工 / 烹饪 / 实验 / 身体感知，几分钟内就能动手'),
    ('出门去','走进真实世界','自然观察 / 城市漫步 / 天文地理，需要抬头或下楼'),
]
# 按「payload.kind + 类目」决定内容形态，而不是只看类目名
WINDOW_CATS = {
    '读一段': {'诗词','散文','小说','古典','文学','哲学','思想','语言','阅读','写作','文献','戏剧'},
    '看一眼': {'名画','壁画','影像','摄影','美术','视觉','电影','设计','书法','表演','建筑','收藏','旅行'},
    '做点事': {'手工','烹饪','整理','生活','实验','食物','绘画','创作','科学','数学','化学','生物','计算机','身体'},
    '出门去': {'运动','户外','散步','城市','自然','地理','环境','历史','天文','声音'},
}
# 内嵌内容按 kind 强制归位：读/看 是内容形态的核心承诺
KIND_WINDOWS = {
    'poem':['读一段'], 'prose':['读一段'], 'thought':['读一段'],
    'visual':['看一眼'],
}

# 旧类目 -> 新类目（把散乱类目收敛到能映射到新窗口的集合）
CAT_MAP = {
    '美术':'名画', '影像':'影像', '文学':'散文', '音乐':'音乐', '摄影':'摄影',
    '书法':'书法', '戏剧':'戏剧', '设计':'设计', '声音':'声音', '表演':'表演',
    '科普':'科学', '学术方法':'思考', '数学':'数学', '天文':'天文', '生物':'生物',
    '历史':'历史', '哲学':'哲学', '经济':'社会', '计算机':'计算机', '化学':'化学',
    '语言':'语言', '医学':'科学', '环境':'环境', '法律':'社会', '社会':'社会', '地理':'地理',
    '手工':'手工', '烹饪':'烹饪', '整理':'整理', '生活':'生活', '实验':'实验', '食物':'食物',
    '运动':'运动', '户外':'户外', '散步':'散步', '身体':'身体', '城市':'城市',
}

# ============ 标签重构 ============
# 删除纯耗时/无区分度的标签（耗时已有 duration 字段）
DROP_TAGS = {'短时','挑战','入门','沉浸','专注','冷门','安静','独处','怀旧','记录','思考','观察'}
TAG_ALIAS = {
    '画画':'绘画','画':'绘画','看电影':'电影','影片':'电影','听歌':'音乐','读书':'阅读',
    '写字':'书写','做手工':'手工','手作':'手工','做饭':'烹饪','做菜':'烹饪',
    '健身':'运动','走路':'散步','户外':'户外','拍照':'摄影','手工':'手工',
    '创作':'创作','表达':'表达','审美':'审美','生活':'生活',
}
# 领域标签优先保留（画像按领域聚合才有意义）
DOMAIN_TAGS = {
 '诗词','散文','小说','古典','文学','哲学','思想','语言','阅读','写作','书写','文献',
 '名画','壁画','影像','摄影','美术','视觉','电影','设计','书法','表演','声音','音乐','戏剧',
 '手工','烹饪','整理','生活','实验','食物','绘画','创作','科学','数学','化学','生物','计算机','天文',
 '运动','户外','散步','身体','城市','自然','地理','环境','历史','社会','心理','经济','法律','医学',
 '冷知识','游戏','记忆','情绪','想象','叙事','考据'
}

def norm_tag(t):
    t = t.strip()
    t = TAG_ALIAS.get(t, t)
    return t

def clean_tags(tagstr, fallback_cat):
    out=[]
    for t in tagstr.split('|'):
        nt = norm_tag(t)
        if not nt or nt in DROP_TAGS or nt in out: continue
        out.append(nt)
    # 保证至少 3 个：补类目 + 领域标签
    if fallback_cat and fallback_cat not in out:
        out.insert(0, fallback_cat)
    for extra in ['日常','体验','新知','小尝试']:
        if len(out)>=3: break
        if extra not in out: out.append(extra)
    return out[:5]

# 空洞/莫名其妙条目：直接剔除，保证「活人感」
DROP_TITLES = {
    '用一把尺子测量身边三样东西','算一算你的一年有多少清醒时间',
    '读一本百科全书的随机一页','读一段法律条文看看它怎么写',
    '做一次「反常识」小调查','查清一个历史事件的另一面',
}

def windows_for(cat, instant=False, kind=None):
    # 内容形态承诺：读一段/看一眼 只收有内嵌内容的卡片，抽到就能读到全文、看到具体作品
    if kind and kind in KIND_WINDOWS:
        return list(KIND_WINDOWS[kind])
    ws=[]
    for w,cats in WINDOW_CATS.items():
        if w in ('读一段','看一眼') and not kind: continue   # 无内嵌内容不进这两个窗口
        if cat in cats: ws.append(w)
    return list(dict.fromkeys(ws))

raw=[]
for batch,win in [
    (raw_wenyi.ITEMS,'读一段'), (raw_xueshu.ITEMS,'做点事'),
    (raw_dongshou.ITEMS,'做点事'), (raw_shenti.ITEMS,'出门去'),
    (raw_xiaoshi.ITEMS,'随手翻'),
]:
    for it in batch: raw.append((win,it))

items=[]; seen=set()
def add_item(title,summary,cat,tags,detail,entry,duration,threshold,payload=None,instant=False):
    if title in seen or title in DROP_TITLES: return
    seen.add(title)
    cat = CAT_MAP.get(cat,cat)
    if instant:
        clean = list(dict.fromkeys(t for t in tags.split('|') if t and t not in DROP_TAGS))[:5]
        if len(clean)<3:
            for extra in ['日常','体验','新知']:
                if len(clean)>=3: break
                if extra not in clean: clean.append(extra)
        tg = clean
    else:
        tg = clean_tags(tags,cat)
    ws = windows_for(cat,instant, payload.get('kind') if payload else None)
    # 画像专用标签：只保留有区分度的领域标签，滤掉「日常/体验/新知/小尝试」等填充词
    profile = [t for t in tg if t in DOMAIN_TAGS or t == cat]
    if not profile: profile = [cat] if cat else tg[:1]
    d = {
        'id':'E%03d'%(len(items)+1),'title':title,'summary':summary,'category':cat,
        'tags':tg,'profileTags':profile,'detail':detail,'entry':entry,
        'duration':duration,'threshold':threshold,'windows':ws,
    }
    if payload: d['payload']=payload
    items.append(d)

# 原始条目
for win,(title,summary,cat,tagstr,detail,entry,duration,threshold) in raw:
    add_item(title,summary,cat,tagstr,detail,entry,duration,threshold)

# 即时内容卡片（内嵌全文）—— 两批，均按上面的窗口定义归类
for batch in (add_instant.ITEMS, add_more.ITEMS, add_curation.ITEMS):
    for title,summary,cat,tags,detail,entry,duration,threshold,kind,work,author,body,guide in batch:
        payload={'kind':kind,'work':work,'author':author,'body':body,'guide':guide}
        add_item(title,summary,cat,tags,detail,entry,duration,threshold,payload,instant=True)

# 兜底：内嵌内容若标成 fact 但类目属于读/看窗口，按内容形态归正
for it in items:
    if it.get('payload') and it['payload']['kind']=='fact':
        c=it['category']
        if c in {'诗词','散文','小说','古典','文学','哲学','思想','语言','阅读','写作','文献','戏剧'}:
            it['payload']['kind']='prose'
        elif c in {'名画','壁画','影像','摄影','美术','视觉','电影','设计','书法','表演','建筑','收藏','旅行'}:
            it['payload']['kind']='visual'

data={
    'meta':{
        'name':'今日一格 · 兴趣探索点数据集','version':'2.0','count':len(items),
        'note':'windows 为空表示仅在「随手翻」全部池中出现；payload 为内嵌即时内容，点开即读。标签已去除纯耗时词。',
        'windowOrder':['随手翻','读一段','看一眼','做点事','出门去'],
    },
    'windows':{
        '随手翻':'全部池随机，不设方向',
        '读一段':'诗词/散文/小说/古典/哲学/语言',
        '看一眼':'名画/壁画/影像/摄影/视觉',
        '做点事':'手工/烹饪/实验/绘画/科学',
        '出门去':'运动/户外/散步/城市/自然',
    },
    'items':items,
}
out=Path('explorations.json'); out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

print('总数:',len(items),'其中即时内容:',sum(1 for i in items if 'payload' in i))
print('类目数:',len({i['category'] for i in items}))
tagcnt=Counter(t for i in items for t in i['tags'])
print('标签数(去重):',len(tagcnt))
print('高频标签TOP15:',tagcnt.most_common(15))
print('短时标签残留:',tagcnt.get('短时',0))
for w in ['读一段','看一眼','做点事','出门去']:
    print(' ',w,sum(1 for i in items if w in i['windows']))
print('仅全部池:',sum(1 for i in items if not i['windows']))
print('文件大小:',out.stat().st_size,'bytes')
