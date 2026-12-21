# -*- coding: utf-8 -*-
"""v5 重构（幂等）：
1. 重新归类：人间只留「详细生活方式」，琐碎小事移入彩蛋；
2. 彩蛋卡文案缩短、对象不具体；
3. 补安全工程卡使知识频道「一半安全工程」；
4. 追加 v5 高质量卡（人间/开眼/远方）；
5. 频道命名与描述突出内容；
6. 同步 data.js 与单文件版。
"""
import json, re, sys
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parent.parent
JP = BASE / 'data' / 'explorations.json'
sys.path.insert(0, str(BASE / 'data'))
from v5_cards import CARDS
from v5_safety_more import CARDS as SAFETY_MORE

# ---------- 频道：魅力名 + 明确内容 ----------
CHANNELS = [
    {"key":"all",   "name":"漫游", "icon":"✦", "desc":"全部 · 不设方向", "hint":"从 600+ 张里抽一张，让随机替你决定今天去哪儿", "tags":[]},
    {"key":"story", "name":"沉浸", "icon":"◖", "desc":"小说 / 影剧 / steam", "hint":"钻进一部具体的作品或一局游戏里，待上一会儿", "tags":[]},
    {"key":"life",  "name":"人间", "icon":"☼", "desc":"生活方式 · vlog", "hint":"一场球赛、一次早市、一整个下午的图书馆——具体的一天", "tags":[]},
    {"key":"place", "name":"远方", "icon":"⌖", "desc":"旅游地点", "hint":"巫家坝、重庆、大理、淄博……去看具体的现场", "tags":[]},
    {"key":"know",  "name":"开眼", "icon":"✳", "desc":"安全工程 + 跨学科", "hint":"一半安全工程，一半 AI 通识、音乐美术等跨学科知识", "tags":[]},
    {"key":"left",  "name":"彩蛋", "icon":"◈", "desc":"简短 · 有意思", "hint":"三两句、对象模糊的小卡，点开就当一枚彩蛋", "tags":[]},
]

# ---------- 额外安全工程卡（补足「一半安全工程」的分量）----------
def se(title, summary, tags, detail, freq=3):
    return (title, summary, '安全工程', tags, detail,
            '搜「'+title.replace('「','').replace('」','')+'」，找一个身边的例子对照看',
            '10-20 分钟', '零门槛', freq, 'know')

SAFETY_EXTRA = [
 se('认识「安全三角」：可燃物、助燃物、点火源','烧起来需要三样东西，缺一样就烧不起来','安全工程 消防',
   '火的三要素是燃料、氧气（助燃物）和点火源——去掉任何一个，火就灭。灭火就是在拆这个三角形：用水降温（去点火源条件）、用灭火器隔绝氧气、把可燃物搬走。你现在就能用这个框架看宿舍：插排是点火源、书本被褥是燃料、空气到处都是。所以真正的防火不是背口诀，是别让三样东西凑到一堆。今晚挪开插排边上的一摞书。'),
 se('搞懂「闪点」和「燃点」的区别','为什么汽油在冬天也能点着，柴油不行','安全工程 消防',
   '闪点是液体表面蒸汽能被短暂点着的最低温度，燃点是能持续燃烧的最低温度。汽油闪点低到零下四十多度，所以冬天一遇火花就轰；柴油闪点五十度以上，常温下用火柴都不容易点着。这就是为什么汽油更危险、储运要求更严。理解这两个词，你就明白为什么「同样是可燃液体」危险等级差这么多——危险是有刻度的，不是一句「易燃」能概括。'),
 se('认识「爆炸极限」','可燃气体不是随便混点空气就会炸','安全工程 爆炸',
   '可燃气体要和空气按一定比例混合才会爆炸，这个范围叫爆炸极限——低于下限太稀、高于上限太浓，都炸不起来。比如天然气爆炸极限约 5%–15%。这在工程上很关键：通风就是为了把浓度压到下限以下，检测仪报警就是盯着这个范围。想想燃气泄漏时为什么不能开关电器——开关那一瞬间的电火花，正好可能落在爆炸极限里。'),
 se('认识「静电」为什么危险','冬天脱毛衣的那下静电，在工厂里能引爆','安全工程 静电',
   '两个物体摩擦会积累静电，电压可达几千伏，平时只是「啪」一下。但在有可燃气体或粉尘的地方，这一下放电的能量足以点燃混合物。所以加油站禁止拍打化纤衣服、化工厂要穿防静电服、油罐车拖一根接地线——都是为了把静电慢慢导走，别让它攒够了突然放。你在干燥的冬天摸门把手前先摸一下墙，其实也是同一个道理。'),
 se('认识「粉尘爆炸」','面粉、糖、木屑扬起来，会变成炸弹','安全工程 爆炸',
   '看似无害的面粉、糖、奶粉、木屑，如果磨成细粉飘在空气中达到一定浓度，遇到点火源会剧烈爆炸——因为颗粒越小，和氧气接触的面积越大，燃烧快到接近爆炸。历史上多起糖厂、面粉厂事故都源于此。所以这些车间严禁明火、要防爆电器、要定期清扫积尘（积尘被扬起才危险）。下次在厨房扬起一把面粉时，你会对这个日常动作多一点敬畏。'),
 se('认识「噪声」也是职业病','听不清别人说话，可能已经是损伤信号','安全工程 职业健康',
   '长期待在 85 分贝以上的环境会造成永久性听力损伤，而且这种损伤是悄悄发生的——先是高频听不清，你以为只是「有点背」。工程上的对策是控制声源、加隔音、戴耳塞，而不是「习惯就好」。你现在就能测一下：用手机的分贝 app 在你常待的宿舍、食堂、施工路边各测一次，超过 85 的地方待久了就该防护。听力一旦丢了不会再生。'),
 se('认识「人机工程学」','桌子太高、屏幕太近，也是安全问题','安全工程 人机工程',
   '人机工程学研究的是「让机器和工具适应人」，而不是让人硬凑合工具。长期用不符合人体工学的桌椅和屏幕，会导致颈椎、腰椎、腕管的慢性损伤——这是实打实的职业病。检查一下你的书桌：屏幕顶端是不是和眼睛齐平？手肘是不是能自然放在桌上 90 度？脚是不是踩得到地？调整这三样，比买任何护颈仪都管用。好的设计不该让你疼。'),
 se('认识「疲劳」和「人为失误」','熬夜后的那个操作，最容易出事','安全工程 人的因素',
   '研究表明，连续清醒 18 小时后的反应能力，相当于血液酒精浓度 0.05%——已经接近酒驾标准。很多重大事故的背后都有疲劳：值夜班、连续加班、单调重复作业。所以安全管理里有强制的休息制度、轮班上限和「工前会状态确认」。这不是矫情，是因为人在疲劳时判断力会断崖式下降。你熬夜赶完ddl后开车或做实验，风险和酒驾差不多。'),
 se('认识「安全观察」：STOP 程序','停下、观察、沟通，把事故掐在发生前','安全工程 行为安全',
   '很多企业推行的行为安全观察（如 STOP）：Stop 停下、Talk 沟通、Observe 观察、Prevent 预防——核心是让人在动手前花几秒看一眼环境和自己的状态。它基于一个事实：绝大多数事故不是因为不知道规则，而是因为那一刻走了神、图了省事。你可以给自己用：做任何有点危险的动作前（用刀、爬高、碰热水），停一秒，看一眼，再动手。这一秒是最便宜的保险。'),
 se('认识「应急预案」为什么要演练','写在纸上的方案，不等于真会做','安全工程 应急',
   '应急预案写得再漂亮，没演练过就等于零——真出事时没人会翻手册。所以消防演习、地震演练的意义在于把步骤变成肌肉记忆：往哪跑、怎么报、谁来断电平。你可以给自己做一次微型演练：假设现在宿舍起火，你能不能在不看手机的情况下说出两个出口、灭火器的位置、以及打给谁。答不上来，就说明你的预案还只在纸上。今天补上这一课。'),
 se('认识「灭火器」的四步用法：提、拔、握、压','别只会认，要会用','安全工程 消防',
   '手提式干粉灭火器用法四字诀：提（提起灭火器）、拔（拔掉保险销）、握（握住喷管对准火焰根部）、压（压下把手）。关键是对准根部而不是火苗上部，否则喷完火还在。还有个前提：只在火刚起、自己有退路时用；火大了立刻撤。很多人见过灭火器但从没真正学过这四步。今天找一个灭火器，不看说明，把这四个动作在空气里比划一遍。'),
 se('认识「电流的趋肤效应」为什么高压更危险','电压越高，越容易把人「吸」住','安全工程 用电安全',
   '很多人以为「高压把人吸住」是错觉，其实和肌肉生理有关：交流电会让肌肉持续收缩，手握住带电体时反而松不开，所以触电时间被拉长、伤害更重。而高压还会击穿空气、产生电弧，不需要直接接触就能放电。这就是「高压危险、别靠近」的原因——不是玄学，是你的身体在电面前根本不听使唤。看到落地的电线，第一反应应该是单脚跳着远离，而不是跑。'),
 se('认识「急救黄金四分钟」','心脏骤停后，大脑能撑的时间很短','安全工程 急救',
   '心脏骤停后，大脑缺氧 4–6 分钟就会开始不可逆损伤，而救护车往往来不了那么快。所以旁的目击者能否立刻做心肺复苏（CPR）、用 AED，决定了生死。CPR 的核心是持续高质量按压：位置在两乳头连线中点、深度 5–6 厘米、频率每分钟 100–120 次。今天花十分钟看一遍红十字会的 CPR 教学视频，手在桌上比划几下。你多会一个技能，身边的人就多一分活下来的机会。'),
 se('认识「风险矩阵」：可能性 × 后果','把模糊的担心，排成一个能决策的表','安全工程 风险评估',
   '风险矩阵用一个二维表来给风险分级：横轴是事故发生的可能性，纵轴是后果严重程度，两者交叉得出红黄绿的风险等级。红色必须立刻处理，绿色可接受。它的价值是把「我有点担心」变成「这是几级风险、要不要现在处理」。你可以用它排宿舍的隐患：充电宝放枕边（可能性中、后果高=红）、桌面有点乱（可能性高、后果低=绿）。排完你就知道今晚该先改哪一条。'),
 se('认识「安全文化」的五个层次','写在墙上的标语，是最低那一层','安全工程 安全文化',
   '安全文化从低到高分五层：本能（凭感觉）、依赖（靠监督）、规则（靠制度）、自主（我自觉）、互助（我也会管别人）。真正的目标是最后两层——不是有人盯着才安全，而是每个人都会主动停下一个不安全动作、并提醒同伴。想想你所在的宿舍或班级：是「没人管就乱来」，还是「有人会主动提醒大家关电」？后者就是安全文化在起作用。'),
 se('认识「List 清单革命」','再聪明的人，也需要一张清单兜底','安全工程 清单',
   '医生阿图·葛文德在《清单革命》里讲：哪怕是最熟练的专家，在高压和疲劳下也会漏掉最简单的步骤，而一张检查清单能把错误率大幅降低。飞行员起飞前逐项念清单，外科医生手术前核对器械，就是这个道理。你也可以给自己做一张——出门前检查「手机、钥匙、学生卡、充电器」，实验前检查「护目镜、通风、废液桶」。清单不是不信任自己，是承认人会忘。'),
 se('认识「HAZOP」：用一个词一个词地找危险','把工艺偏差系统地过一遍','安全工程 工艺安全',
   'HAZOP（危险与可操作性分析）是化工行业最经典的危险辨识方法：把工艺流程拆成一段段，对每一段用「引导词」提问——流量过多、过少、无、反向、温度过高……然后问「这个偏差会带来什么后果、现有保护够不够」。比如「冷却水无流量→反应釜超温→可能失控」。它厉害在系统性：不靠某人灵光一现，而是用一套词把每种可能的偏离都问一遍。'),
 se('认识「安全阀」和「泄爆口」','故意留一个最薄弱的地方，是为了保住整体','安全工程 设备安全',
   '压力容器上会装安全阀：压力超过设定值时自动开启泄压，防止容器炸裂。厂房的泄爆墙、泄爆窗也是同理——爆炸时让能量从这些薄弱环节有控制地泄出去，保住主结构和人员。这是一种反直觉的智慧：不是把所有地方都做最强，而是故意设计一个「可牺牲点」来保护整体。想想你宿舍的插排有没有过载保护跳闸——那就是电路给你的安全阀，跳了别硬按回去。'),
 se('认识「LEC」里的 E：暴露频率','为什么「偶尔一次」和「天天如此」完全不同','安全工程 风险评估',
   'LEC 风险评价法里，E 代表暴露于危险环境的频繁程度：连续暴露给 10 分、每天一次给 6 分、每周一次给 3 分、每年几次给 1 分。同样一个危险，天天接触和一年碰一次，风险分能差十倍。这解释了很多直觉之外的结论：轻微但高频的重复动作（比如每天久坐、反复弯腰搬东西）累积起来的风险，往往比一次性的大危险更值得管。想想你每天重复次数最多的那个动作。'),
 se('认识「失效安全」fail-safe','好的系统，坏掉时会停在最安全的状态','安全工程 设计原则',
   'Fail-safe（失效安全）是工程设计的重要原则：系统出故障时，要自动落到最安全的状态，而不是最危险的状态。比如电梯的制动器是「通电松开、断电抱死」——一旦断电，弹簧会把闸死死抱住，而不是让轿厢自由落体；高铁的信号系统默认红灯，只有确认安全才转绿。这个原则反过来也能用在生活里：设计一个方案时问一句「如果它出问题，会停在安全状态吗」。'),
]

# ---------- 人间只留「详细生活方式」；琐碎小事移到彩蛋 ----------
# 这些是「零碎、对象不具体、三两句能说完」的小事 category，归彩蛋
TRIVIAL_CATS = {'摄影','声音','手工','身体','整理','书写','动手','小事','收藏','书法','绘画','设计','实验','环境','展览'}
# 生活方式类 category，留人间
LIFE_CATS = {'生活','食物','烹饪','运动','社交','球赛','逛市场','图书馆','深夜食堂','逛市集','骑行','看日出',
             'Livehouse','露营','剧本杀','早八vlog','看比赛','食堂','取快递','无用之事','旧书店','慢炖','志愿活动','城市漫步','运动一下'}

V5_IDS = None

def short_detail(text):
    """把彩蛋卡文案缩短为 1–2 句、对象不具体的小卡文案。"""
    parts = re.split(r'(?<=[。！？])', text.strip())
    parts = [p for p in parts if p.strip()]
    if not parts: return text[:60]
    out = parts[0]
    if len(out) < 34 and len(parts) > 1:
        out += parts[1]
    # 彩蛋卡整体压到 70 字以内
    if len(out) > 72:
        out = out[:70].rstrip('，、；：') + '。'
    return out

def load():
    return json.loads(JP.read_text(encoding='utf-8'))

def main():
    d = load()
    items = d['items']

    # 1) 幂等：剔除 v5 自建卡
    items = [it for it in items if it.get('sourceLevel') != 'v5-curated']
    maxid = max(int(it['id'].lstrip('E')) for it in items)

    # 2) 重新归类：人间里的琐碎小事 -> 彩蛋，并缩短文案
    moved = 0
    for it in items:
        cat = it.get('category','')
        # 安全工程永远归开眼
        if cat == '安全工程' or cat == '人工智能':
            it['bucket'] = 'know'; continue
        # 琐碎小事 -> 彩蛋（仅限原本在人间/彩蛋的）
        if cat in TRIVIAL_CATS and it.get('bucket') in ('life','left',None):
            it['bucket'] = 'left'
            it['detail'] = short_detail(it.get('detail',''))
            moved += 1
        # 生活方式卡 -> 人间，且保证文案充实
        elif cat in LIFE_CATS:
            it['bucket'] = 'life'
        # 把名画/音乐里纯「看一眼/听一段」的浅卡移到彩蛋，知识频道留知识型卡
        elif cat in ('名画','音乐') and it.get('bucket')=='know' and re.match(r'^(看|听|画|临|拍)', it.get('title','')):
            it['bucket'] = 'left'
            it['detail'] = short_detail(it.get('detail',''))

    # 3) 追加 v5 卡 + 安全工程补充卡
    added = 0
    def append_card(title, summary, category, tags, detail, entry='', duration='10-20 分钟',
                    threshold='零门槛', freq=3, bucket='know'):
        nonlocal maxid
        maxid += 1
        items.append({
            'id':'E%03d' % maxid, 'title':title, 'summary':summary, 'category':category,
            'tags':tags, 'profileTags':tags, 'detail':detail, 'entry':entry or ('搜「'+title+'」，找一个身边的例子对照看'),
            'duration':duration, 'threshold':threshold, 'windows':[], 'freq':freq,
            'sourceLevel':'v5-curated', 'source':'自编·内容重构', 'payload':None, 'bucket':bucket
        })

    for t in CARDS + SAFETY_EXTRA:
        title, summary, category, tags, detail, entry, duration, threshold, freq, bucket = t
        append_card(title, summary, category, tags, detail, entry, duration, threshold, freq, bucket)
    # 第二批安全工程卡
    for title, summary, tags, detail in SAFETY_MORE:
        append_card(title, summary, '安全工程', tags, detail, bucket='know')

    d['items'] = items
    d['channels'] = CHANNELS
    if 'meta' not in d: d['meta'] = {}
    d['meta']['note'] = ('v5：人间只留详细生活方式（琐碎小事移入彩蛋并缩短）；'
                         '开眼=安全工程+跨学科，安全工程大幅补齐；彩蛋为简短小卡；'
                         '频道名保留魅力名并补内容副标题。')
    JP.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')

    # 4) 同步 data.js 与单文件版
    payload = json.dumps(d, ensure_ascii=False, separators=(',',':'))
    (BASE/'data.js').write_text('/* 自动生成，勿手改。来源：data/explorations.json */\nvar EXPLORATIONS = '+payload+';\n', encoding='utf-8')
    idx = (BASE/'index.html').read_text(encoding='utf-8')
    css = (BASE/'style.css').read_text(encoding='utf-8')
    app = (BASE/'app.js').read_text(encoding='utf-8')
    mini = (BASE/'mini_data.js').read_text(encoding='utf-8')
    single = idx.replace('<link rel="stylesheet" href="style.css">', '<style>\n'+css+'\n</style>')
    single = single.replace('<script src="data.js"></script>', '<script>\n'+(BASE/'data.js').read_text(encoding='utf-8')+'\n</script>')
    single = single.replace('<script src="mini_data.js"></script>', '<script>\n'+mini+'\n</script>')
    single = single.replace('<script src="app.js"></script>', '<script>\n'+app+'\n</script>')
    (BASE/'今日一格-单文件版.html').write_text(single, encoding='utf-8')

    # 5) 统计
    b = Counter(it.get('bucket') for it in items)
    know = [it for it in items if it.get('bucket')=='know']
    safety = [it for it in know if it.get('category')=='安全工程']
    print('total', len(items), '| moved-to-left', moved, '| added', added)
    print('buckets', dict(b))
    print('know total', len(know), '| safety', len(safety), '| ratio', round(len(safety)/max(1,len(know)),2))
    avg_left = sum(len(it.get('detail','')) for it in items if it.get('bucket')=='left') // max(1,b['left'])
    avg_life = sum(len(it.get('detail','')) for it in items if it.get('bucket')=='life') // max(1,b['life'])
    print('avg detail: left', avg_left, '| life', avg_life)

if __name__ == '__main__':
    main()
