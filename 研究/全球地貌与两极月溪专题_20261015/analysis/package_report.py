"""Package source registry, 42-item inventory and checks; no project writes."""
from pathlib import Path
import re,json,csv,hashlib
OUT=Path(__file__).resolve().parents[1]
def save(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
records=[
('M01','IAU/USGS Moon target feature categories','https://planetarynames.wr.usgs.gov/Page/MOON/target','已读检索类别及GIS定位/精度警示','19个检索类别不是19种地质过程；名称界线不能作科学单元边界'),
('M02','IAU/USGS Descriptor Terms','https://planetarynames.wr.usgs.gov/DescriptorTerms','已读术语表相关项','名称/形态描述不唯一对应成因'),
('M03','USGS Unified Geologic Map of the Moon, edition 2','https://astrogeology.usgs.gov/search/map/Moon/Geology/Unified_Geologic_Map_of_the_Moon_GIS_v2/','复用前轮已读产品说明；本轮实际读取本地DBF/字段和代码适配','实际49符号/32描述/10线TYPE；比例尺不支持米级雕刻'),
('M04','NASA Moon Composition','https://science.nasa.gov/moon/composition/','已读表面地貌/高地月海/月壤段','专业概览；不是每类参数的实测统计'),
('M05','LROC Retracing the Steps of Apollo 15','https://lroc.im-ldi.com/images/450','已读Station9A、图像背景、岩层和任务上下文','1.3km/400m是量级说明，不是每个断面固定值'),
('M06','LROC Apollo15 DTM','https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO15','已读完整产品元数据/方法说明；另读view_rdr_product页的大小','2m网格，位置/范围/质量字段；未下载或分析DTM栅格本身'),
('M07','NASA SVS CGI Moon Kit','https://svs.gsfc.nasa.gov/4720/','已读高度编码、颜色极区来源、面向渲染限制','本地source是旧期产品；网页有2025新颜色版，不自动替换'),
('M08','NASA PGDA A New View of the Lunar South Pole from LOLA','https://pgda.gsfc.nasa.gov/products/90','已读frame/投影、DEM/count/effective resolution/error和产品大小','只指南极，未下载多GB数据，不据像元大小承诺真实精度'),
('M09','PDS LRO LOLA data overview and polar GDR index','https://pds-geosciences.wustl.edu/missions/lro/lola.htm','已读总览并打开极区GDR目录索引','北极具体候选未逐label选定；不镜像南极数据'),
('M10','NASA SVS Permanently Shadowed Regions','https://svs.gsfc.nasa.gov/11218/','读取官方PSR说明，并核对NASA LRO永久阴影说明检索内容','当前阴影/长期阴影/热环境必须区分；未运行长期天文模型'),
('M11','NASA Moon Water and Ices','https://science.nasa.gov/moon/moon-water-and-ices/','已读确认水冰和sunlit/shadowed段','水/冰存在不等于每个PSR的厚度或可采储量'),
('M12','NASA PGDA SLDEM2015','https://pgda.gsfc.nasa.gov/products/54','已读产品介绍；部分重读超时，结合官方CGI数据推荐与前轮资料复核','±60°和512ppd；不能补两极，未取全量栅格'),
('M13','NASA Shrinking Moon: polar faults and moonquakes','https://www.nasa.gov/solar-system/moon/shrinking-moon-causing-moonquakes-and-faults-near-lunar-south-pole/','已读断层/坡面变化正文；没有阅读其链接论文全文','支持构造/滑坡环境；不推实时月震模拟'),
('M14','NASA Solar Wind on the Moon','https://science.nasa.gov/moon/solar-wind/','已读局部磁场/漩涡/空间风化正文','光学图案不直接抬成山脊；精确形成机制仍研究'),
('M15','LROC Pits Atlas','https://lroc.im-ldi.com/atlases/pits/list','已读目录结构及Marius等条目','位置/尺寸目录，不等于每个坑均连通熔岩管或已知地下形态'),
('M16','LROC Mysteries of Compton Crater','https://lroc.im-ldi.com/images/1074','已读裂底坑/侵入与松弛两种模型正文','专家任务说明，未声称取得Jozwiak2012论文全文'),
('M17','LROC Marius Hills Pit and Cones DTM','https://data.lroc.im-ldi.com/lroc/view_rdr_product/NAC_DTM_MARIUSCONE','已读产品页面','4m、范围/大小可查；未下载DEM，不给锥体全球统计'),
('M18','LROC Inside Hyginus Crater','https://lroc.im-ldi.com/images/542','已读地貌证据与提出的火山/坍塌解释','形成顺序属于解释模型，不是本轮逐过程测量'),
('M19','LROC IMPs: Young Lunar Volcanism?','https://lroc.im-ldi.com/images/1169','已读专家正文；核对原论文/综述检索摘要，未逐篇读全文','只按形态列入清单，不给确定喷发年龄'),
('M20','LROC Rille within a rille','https://lroc.im-ldi.com/images/108','已读全文说明','侵蚀/建造/塌陷贡献可不同，不把所有月溪统一解释'),
('M21','Microsoft/Minecraft Working with Jigsaw Structures','https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/jigsawtutorial?view=minecraft-bedrock-stable','已读连接点、模板池、processor、fallback与place/locate示例','示例含实验特性；不是全版本内部源码审计，不作为月球地质证据'),
('M22','Epic Landscape Splines','https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-splines-in-unreal-engine','已读形态/高度/材质层/沿线Mesh相关正文','是UE机制；Godot需适配，非现成功能，非月溪物理模拟'),
('M23','Hello Games Worlds Part I','https://www.nomanssky.com/worlds-part-i-update/','已读官方公开页面的世界内容/视觉能力介绍；不解析私有代码','仅架构/产品参考，不能据页面推出精确内部算法'),
('M24','Guerrilla GPU-Based Procedural Placement in Horizon Zero Dawn','https://www.guerrilla-games.com/read/gpu-based-procedural-placement-in-horizon-zero-dawn','复用上一轮本地官方HTML简介；本轮网络尝试超时','完整讲义约238.7MB未读/未下载，非源码审计'),
('M25','LROC Mons Hadley DTM','https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_MONSHADLEY1','已读元数据/范围/质量与方法说明','MONSHADLEY1不是APOLLO15，不能按相似名字替换'),
]
sources=[]
for id,title,url,scope,limit in records:
    sources.append({'id':id,'title':title,'url':url,'accessed_date':'2026-10-15','reading_scope':scope,'limitations':limit,
                    'new_download_bytes':0,'rights':'原页面/产品许可各自适用；本轮只引用说明，不重新分发源资产'})
save('sources.json',{'date':'2026-10-15','new_source_download_bytes':0,'sources':sources,
 'attempted_not_used_as_fulltext':[{'title':'Past extent of lunar permanently shadowed areas','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC10499310/','status':'browser recaptcha; not treated as full-text evidence'}],
 'local_inputs':{'height_manifest':'../../../../项目/data/manifest.json','source_analysis':'analysis/source_inspection.json','prior_microstructure_research':'../README_AI.md'},
 'large_files_not_downloaded':[{'product':'NAC_DTM_APOLLO15.TIF','size_as_page':'139.59 MB','url':'https://data.lroc.im-ldi.com/lroc/view_rdr_product/NAC_DTM_APOLLO15'},
 {'product':'LDEM_80S_80MPP_ADJ.TIF','size_as_page':'181M','url':'https://pgda.gsfc.nasa.gov/products/90'},
 {'product':'LDEM_80S_20MPP_ADJ.TIF','size_as_page':'2.6G','url':'https://pgda.gsfc.nasa.gov/products/90'}]})

inventory=[]
text=(OUT/'01_月球地貌分类与覆盖矩阵.md').read_text(encoding='utf8')
for line in text.splitlines():
    if re.match(r'^\| [A-H]\d\d \|',line):
        cols=[c.strip() for c in line.strip('|').split('|')]
        inventory.append({'id':cols[0],'group':cols[0][0],'name':cols[1],
                          'details':' | '.join(cols[2:]),'classification_status':'project coverage inventory; non-exclusive, not official global taxonomy'})
assert len(inventory)==42 and len({r['id'] for r in inventory})==42
with (OUT/'landform_inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(inventory[0]));wr.writeheader();wr.writerows(inventory)

old=OUT.parent.parent/'第二阶段研究_20261014'
photos=json.loads((old/'photo_verified_index.json').read_text(encoding='utf8'))
used=[]
for id in ['as15-89-12100','as15-85-11425']:
    p=next(x for x in photos if x['nasa_id'].lower()==id)
    path=old/p['file'];assert sha(path)==p['sha256']
    used.append({'nasa_id':id,'source_url':p['source'],'local_file_relative_to_research_root':'../../第二阶段研究_20261014/'+p['file'],
                 'sha256':p['sha256'],'viewed_this_turn':True,'scale':'metadata distance/context only; no image-plane metrology',
                 'credit':'NASA Apollo15','new_download_bytes':0,'limitations':'same mission region, strong shadows and reticle; not independent global statistics'})
save('analysis/photo_reuse.json',used)
baseline=json.loads((OUT/'analysis/baseline.json').read_text(encoding='utf8'))
changed=[r['path'] for r in baseline['files'] if not Path(r['path']).is_file() or sha(Path(r['path']))!=r['sha256']]
links=[]
for p in OUT.glob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
        if '://' not in target:
            links.append({'from':p.name,'target':target,'exists':(p.parent/target.split('#')[0]).exists()})
all_source_ids={r['id'] for r in sources}
mentioned=set()
for p in OUT.glob('*.md'):mentioned.update(re.findall(r'\bM\d\d\b',p.read_text(encoding='utf8')))
assert mentioned<=all_source_ids,mentioned-all_source_ids
assert all(r['exists'] for r in links)
checks={'date':'2026-10-15','inventory_count':len(inventory),'group_counts':{g:sum(r['group']==g for r in inventory) for g in 'ABCDEFGH'},
 'sources':len(sources),'local_link_count':len(links),'all_local_links_exist':True,'protected_file_count':len(baseline['files']),
 'protected_files_changed_since_snapshot':changed,'scope_note':'selected-file check, not full workspace/concurrency attribution; this research does not write project files',
 'game_run':False,'new_source_download_bytes':0,'photos_reused_verified':len(used)}
save('analysis/delivery_checks.json',checks)
print(json.dumps(checks,ensure_ascii=False))
