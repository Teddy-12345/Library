import urllib.request, pathlib, hashlib, json, concurrent.futures, time
ROOT=pathlib.Path(__file__).resolve().parent.parent / '数据'
items=[
('坑目录/Robbins_2018_shapefile.zip','https://asc-astropedia.s3.us-west-2.amazonaws.com/Moon/Research/Craters/Ancillary/Catalog_Moon_Release_20180815_shapefile180.zip',137500989),
('地质分区/Unified_Geologic_Map_GIS_v2.zip','https://asc-astropedia.s3.us-west-2.amazonaws.com/Moon/Geology/Unified_Geologic_Map_of_the_Moon_GIS_v2.zip',224413040),
('论文/Robbins_2018_catalog_methods.pdf','https://www.hou.usra.edu/meetings/lpsc2018/eposter/2443.pdf',None),
('论文/Robbins_2017_catalog.pdf','https://www.hou.usra.edu/meetings/lpsc2017/pdf/1631.pdf',None),
('论文/Unified_geologic_map_2020.pdf','https://www.hou.usra.edu/meetings/lpsc2020/pdf/2760.pdf',None),
('论文/Apollo_soil_reference.pdf','https://www.nasa.gov/sites/default/files/atoms/files/taylor_apollo_vs_simulant.pdf',None),
('论文/Apollo17_site_map.pdf','https://astrogeology.usgs.gov/ckan/dataset/2f509e69-cd20-4638-ab63-618135c776b3/resource/fca2a030-bb4f-48ad-9f61-f0d122a4812b/download/apollo17_15000_rgb_reduced.pdf',None),
]
def fetch(item):
 name,url,size=item;p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 try:
  if not p.exists():
   q=p.with_suffix(p.suffix+'.partial')
   with urllib.request.urlopen(url,timeout=60) as r,q.open('wb') as f:
    while True:
     b=r.read(1024*1024)
     if not b:break
     f.write(b)
   if size and q.stat().st_size!=size:raise ValueError('size mismatch')
   q.replace(p)
  magic=p.open('rb').read(4)
  if p.suffix=='.pdf' and magic!=b'%PDF':raise ValueError('not PDF')
  if p.suffix=='.zip' and magic[:2]!=b'PK':raise ValueError('not ZIP')
  sha=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
  print('OK',name,p.stat().st_size,flush=True)
  return dict(file=name,url=url,bytes=p.stat().st_size,sha256=sha,status='ok')
 except Exception as e:
  print('FAILED',name,str(e),flush=True);return dict(file=name,url=url,status='failed',error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:results=list(ex.map(fetch,items))
(ROOT/'download_manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
