#!/usr/bin/env python3
"""创始人IP操盘手：检查并构建 WorkBuddy 专家包。
用法：在仓库根目录运行 python3 plugins/founder-ip-operator/scripts/build_expert.py
检查规则照口播剪辑助手、公众号排版助手两个专家包过审时的《专家包配置说明》要求整理；
压缩包第一层就是 .codebuddy-plugin、agents、avatars、skills、README.md。"""
from __future__ import annotations
import json, re, sys, tempfile, zipfile
from pathlib import Path

NAME = 'founder-ip-operator'
PLUGIN = Path(__file__).resolve().parent.parent
SKILL = PLUGIN / 'skills' / NAME
EXPERT = PLUGIN / 'expert'
SKIP_FILES = {'首次面谈必问清单.pdf'}   # 平台不收 PDF
CATEGORIES = ['01-ProductDesign', '02-Engineering', '03-GameSpatial', '04-DataAI', '05-MarketingGrowth', '06-ContentCreative',
              '07-SalesCommerce', '08-FinanceInvestment', '09-OperationsHR', '10-ProjectQuality', '11-SecurityCompliance',
              '12-IndustryConsultant', '13-TencentZone', '14-WorldWise', '15-Education']


def require(ok, msg):
    if not ok:
        sys.exit('【不通过】' + msg)


def skill_version() -> str:
    front = re.match(r'\A---\n(.*?)\n---\n', (SKILL / 'SKILL.md').read_text(encoding='utf-8'), re.S)
    require(front, 'SKILL.md 缺少开头的元数据')
    m = re.search(r'(?m)^  version: "(\d+\.\d+\.\d+)"$', front.group(1))
    require(m, 'SKILL.md 里找不到版本号')
    return m.group(1)


def validate(ver: str) -> dict:
    j = json.loads((EXPERT / '.codebuddy-plugin/plugin.json').read_text(encoding='utf-8'))
    require(j.get('name') == NAME and re.fullmatch(r'[a-z][a-z0-9-]*', j['name']), '专家标识要是 ' + NAME + '，和平台上已发布的对上')
    require(j.get('plugin') == j.get('agentName') == NAME, 'plugin、agentName 要和 name 一样')
    require(j.get('expertType') == 'agent', 'expertType 要写 agent')
    require(j.get('version') == ver, f'专家包版本 {j.get("version")} 和技能版本 {ver} 不一致')
    require(j.get('description') and j['description'].isascii(), 'description 要写英文')
    require(j.get('author', {}).get('name') and '@' in j.get('author', {}).get('email', ''), '作者要有名字和邮箱')
    for k in ('displayName', 'profession', 'displayDescription', 'defaultInitPrompt'):
        require(isinstance(j.get(k), dict) and j[k].get('zh') and j[k].get('en'), f'{k} 要有中文和英文')
    n = len(j['displayDescription']['zh'])
    require(40 <= n <= 50, f'展示描述中文要 40–50 个字，现在 {n} 个')
    for k in ('tags', 'quickPrompts'):
        require(len(j.get(k, [])) == 3 and all(x.get('zh') and x.get('en') for x in j[k]), f'{k} 要正好 3 个，中英文都有')
    require(j['defaultInitPrompt'] == j['quickPrompts'][0], '默认提示语要和第一条推荐提问一样')
    require(j.get('categoryId') in CATEGORIES, '分类不在平台给的 15 个里')
    from PIL import Image
    av = EXPERT / j['avatar']
    require(av.is_file(), '头像文件不存在')
    im = Image.open(av)
    require(im.size == (512, 512) and im.format in ('PNG', 'JPEG'), '头像要 512×512 的 PNG 或 JPG')
    require(av.stat().st_size <= 500 * 1024, '头像不能超过 500KB')
    require(j.get('agents') == [f'./agents/{NAME}.md'] and (EXPERT / 'agents' / f'{NAME}.md').is_file(), 'agents 文件不对')
    fm = re.match(r'\A---\n(.*?)\n---\n', (EXPERT / 'agents' / f'{NAME}.md').read_text(encoding='utf-8'), re.S)
    require(fm, '专家守则缺少开头的元数据')
    fm = fm.group(1)
    require(re.search(r'(?m)^name: ' + NAME + '$', fm), '专家守则里的 name 要和 agentName 一样')
    require(re.search(r'(?m)^description: [ -~]+$', fm), '专家守则里的 description 要写英文')
    for k in ('displayName', 'profession'):
        require(re.search(r'(?m)^' + k + r':\n  en: .+\n  zh: .+$', fm), f'专家守则里的 {k} 要有 en 和 zh')
        require(f'"{j[k]["zh"]}"' in fm and f'"{j[k]["en"]}"' in fm, f'专家守则里的 {k} 和配置不一致')
    require(re.findall(r'(?m)^  - (.+)$', fm.split('skills:')[-1]) == [NAME], '专家守则预加载的技能要是 ' + NAME)
    require(j.get('skills') == [f'./skills/{NAME}'], '专家包 skills 要指向 ./skills/' + NAME)
    require(f'版本 {ver}' in (EXPERT / 'README.md').read_text(encoding='utf-8'), '专家包 README 里的版本号没跟着改')
    print(f"检查通过：{j['displayName']['zh']}（{NAME}）版本 {ver}，展示描述 {n} 字")
    return j


def package(ver: str, j: dict) -> Path:
    repo = PLUGIN.parent.parent
    out = (repo / 'output') if (repo / '.codebuddy-plugin/marketplace.json').exists() else (PLUGIN / 'output')
    out.mkdir(exist_ok=True)
    skip = lambda p: '__pycache__' in p.parts or p.suffix == '.pyc' or p.name in SKIP_FILES or p.name == '.DS_Store'
    z = out / f"{j['displayName']['zh']}-专家包-{ver}.zip"
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
        for p in sorted(EXPERT.rglob('*')):
            if p.is_file() and not skip(p):
                f.write(p, p.relative_to(EXPERT))
        for p in sorted(SKILL.rglob('*')):
            if p.is_file() and not skip(p):
                f.write(p, Path('skills') / NAME / p.relative_to(SKILL))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_refs
    with tempfile.TemporaryDirectory() as t:
        zipfile.ZipFile(z).extractall(t)
        problems = check_refs.check(t)
    for doc, ref, why in problems:
        print(f'  【问题】{doc}：{why} → {ref}')
    require(not problems, '专家包里有文档提到了包里没有的文件（平台会判“内置文件缺失”驳回）')
    print('引用检查：文档里提到的文件全部找得到')
    print('已构建：', z)
    return z


if __name__ == '__main__':
    v = skill_version()
    package(v, validate(v))
