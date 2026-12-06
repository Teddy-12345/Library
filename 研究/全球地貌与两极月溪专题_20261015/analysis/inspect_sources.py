"""Read-only source analysis; all output stays under this research directory."""
from pathlib import Path
import sys, json, math, csv, hashlib, importlib.util
import numpy as np
OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[3]
PROJECT=ROOT/'项目'
R=1737400.0
def save(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
protected=list((PROJECT/'terrain_core').glob('*.py'))+list((PROJECT/'scripts').glob('*.gd'))+[PROJECT/'project.godot',PROJECT/'data/manifest.json']
protected+=list((ROOT/'文档/00_规范与计划').glob('*.md'))
if not (OUT/'analysis/baseline.json').exists():
    save('analysis/baseline.json',{'note':'Selected engineering/source and locked-plan files; captured before research analysis; no game run',
        'files':[{'path':str(p),'sha256':sha(p)} for p in protected]})
m=json.loads((PROJECT/'data/manifest.json').read_text(encoding='utf8'))
h=m['height'];W=h['width'];H=h['height'];T=h['tile_size']
arr=np.memmap(PROJECT/'data/height.bin',mode='r',dtype='<u2',shape=(h['rows'],h['columns'],T,T))
def pixels(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,dtype=np.int64)%W,np.clip(np.asarray(y,dtype=np.int64),0,H-1))
    return arr[y//T,x//T,y%T,x%T].astype(float)*.5-10000
def sample(lon,lat,adjust=False):
    lon,lat=np.broadcast_arrays(np.asarray(lon,float),np.asarray(lat,float))
    px=((lon+180)%360)/360*W-.5;py=np.clip((90-lat)/180*H-.5,0,H-1)
    x=np.floor(px).astype(np.int64);y=np.floor(py).astype(np.int64);fx=px-x;fy=py-y
    v=(pixels(x,y)*(1-fx)+pixels(x+1,y)*fx)*(1-fy)+(pixels(x,y+1)*(1-fx)+pixels(x+1,y+1)*fx)*fy
    if adjust:
        q=np.clip((90-np.abs(lat))/(90/H),0,1);s=q*q*(3-2*q)
        mean=np.where(lat>=0,pixels(np.arange(W),0).mean(),pixels(np.arange(W),H-1).mean())
        v=np.where(np.abs(lat)>90-90/H,mean+(v-mean)*s,v)
    return v
rows=[]
for y in [0,1,31,63,127,H-128,H-64,H-32,H-2,H-1]:
    v=pixels(np.arange(W),y)
    rows.append({'row':y,'pixel_center_lat_deg':90-(y+.5)/H*180,'min_m':float(v.min()),'max_m':float(v.max()),
                 'mean_m':float(v.mean()),'std_m':float(v.std()),'encoded_zero_count':int((v==-10000).sum())})
pole=[]
for lat in [-90,-89.999,-89.99,-89.9,89.9,89.99,89.999,90]:
    lo=np.arange(-180,180,.5);raw=sample(lo,lat);fixed=sample(lo,lat,True)
    pole.append({'lat_deg':lat,'unadjusted_lon_range_m':float(np.ptp(raw)),'packed_polar_adjusted_lon_range_m':float(np.ptp(fixed))})
profiles=[]
longitudes=np.linspace(3.0,4.2,769)
with (OUT/'analysis/hadley_source_profiles.csv').open('w',encoding='utf8',newline='') as f:
    wr=csv.writer(f);wr.writerow(['lat_deg','east_lon_deg','source_linear_height_m','sampling_note'])
    for lat in [25.85,26.04,26.13]:
        v=sample(longitudes,lat)
        for lon,height in zip(longitudes,v):wr.writerow([lat,float(lon),float(height),'oversampled 64ppd source; not new observations'])
        profiles.append({'lat_deg':lat,'lon_range_deg':[3.0,4.2],'min_m':float(v.min()),'max_m':float(v.max()),
                         'lon_at_min_deg':float(longitudes[np.argmin(v)]),'values_m':v.tolist()})
spec=importlib.util.spec_from_file_location('research_shapefile',PROJECT/'terrain_core/vendor/shapefile.py')
sf=importlib.util.module_from_spec(spec);spec.loader.exec_module(sf)
GIS=ROOT/'文档/03_原始资料与参考/地质分区/解压数据/Unified_Geologic_Map_of_the_Moon_GIS/Lunar_GIS/Shapefiles'
gis={}
from collections import Counter
for name in ['GeoUnits','Linear_Features','GeoContacts','Labels_Global']:
    reader=sf.Reader(str(GIS/(name+'.shp')))
    fields=[x[0] for x in reader.fields[1:]];counters={field:Counter() for field in fields if any(s in field.lower() for s in ['unit','type','desc','name']) or field in ['FIRST_Un_1','FIRST_Un_2']}
    hadley=[]
    for rec in reader.iterRecords():
        d=rec.as_dict()
        for key,c in counters.items():c[str(d[key])]+=1
        if 'hadley' in str(d).lower():hadley.append(d)
    gis[name]={'records':len(reader),'fields':fields,'field_values':{key:dict(c) for key,c in counters.items()},'hadley_records':hadley,
               'sha256_dbf':sha(GIS/(name+'.dbf'))}
    # Labels can have thousands of unique proper names: retain names matching Hadley, not a needless copy of the catalogue.
    if name=='Labels_Global':gis[name]['field_values']={}
save('analysis/source_inspection.json',{'radius_m':R,'source_manifest':m,'nominal_north_south_pixel_m':math.pi*R/H,
 'pixel_east_west_at_hadley_m':math.pi*R/H*math.cos(math.radians(26.04)),
 'source_half_pixel_polar_cap_m':math.pi*R/(2*H),'polar_source_rows':rows,'pole_consistency':pole,
 'hadley_profiles_summary':[{k:v for k,v in p.items() if k!='values_m'} for p in profiles],
 'geology_inventory':gis,'limitations':['linear source-only profiles; not complete runtime enhanced terrain','unregistered profiles cannot identify a trough as Hadley rille','no new high-resolution DEM/ground truth acquired','no game run or source/configuration changes']})
reader=sf.Reader(str(GIS/'Linear_Features.shp'))
prj=(GIS/'Linear_Features.prj').read_text()
assert '1737400' in prj and 'Equidistant_Cylindrical' in prj
features=[]
for item in reader.iterShapeRecords():
    d=item.record.as_dict()
    if d['TYPE']!='channel (volcanic)':continue
    points=np.asarray(item.shape.points,float)
    lonlat=np.rad2deg(points[:,:2]/R)
    if not (lonlat[:,0].max()>=3.0 and lonlat[:,0].min()<=4.5 and lonlat[:,1].max()>=25 and lonlat[:,1].min()<=27.5):continue
    edges=list(item.shape.parts)+[len(points)]
    parts=[lonlat[a:b].tolist() for a,b in zip(edges,edges[1:])]
    geom={'type':'LineString','coordinates':parts[0]} if len(parts)==1 else {'type':'MultiLineString','coordinates':parts}
    features.append({'type':'Feature','id':'local-usgs-linear-record-'+str(item.record.oid),
        'geometry':geom,'properties':{'original_record_index':item.record.oid,'type':d['TYPE'],
          'provenance':'USGS unified geologic map 1:5M, local GIS; spherical equidistant cylindrical transformed to lunar east lon/planetocentric lat',
          'not_yet_identified_as_named_rille':True,'not_for_metre_scale_sculpting':True}})
save('analysis/hadley_vicinity_coarse_channels.geojson',{'type':'FeatureCollection',
 'coordinate_note':'Moon radius 1737400m, east-positive degrees; not WGS84 Earth; bounding selection, not clipped geometry',
 'features':features})
try:
    import os
    os.environ['MPLCONFIGDIR']=str(OUT/'analysis/mplconfig')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(12,4),layout='constrained')
    for p in profiles:axes[0].plot(longitudes,p['values_m'],label=f"lat {p['lat_deg']:.2f} deg")
    axes[0].set(xlabel='East longitude (deg)',ylabel='Height above reference radius (m)',title='Hadley vicinity: 64 ppd source only')
    axes[0].legend();axes[0].grid(alpha=.2)
    for lat in [89.999,90.0]:
        lo=np.linspace(-180,180,721)
        axes[1].plot(lo,sample(lo,lat),label=f'raw {lat} deg',alpha=.65)
    axes[1].plot(lo,sample(lo,90,True),label='current pole mean',linestyle='--')
    axes[1].set(xlabel='Longitude at/near north pole (deg)',ylabel='Source height (m)',title='Coordinate continuation, not new polar data')
    axes[1].legend();axes[1].grid(alpha=.2)
    (OUT/'figures').mkdir(exist_ok=True)
    fig.savefig(OUT/'figures/source_profiles.png',dpi=150);fig.savefig(OUT/'figures/source_profiles.svg');plt.close(fig)
except ImportError:
    pass
print(json.dumps({'source_pixel_m':math.pi*R/H,'pole_rows':rows[:2]+rows[-2:],
                  'gis':{k:{'records':v['records'],'fields':v['fields'],'value_counts':{f:len(c) for f,c in v['field_values'].items()},'hadley':v['hadley_records']} for k,v in gis.items()},
                  'protected_files':len(protected)},ensure_ascii=False))
