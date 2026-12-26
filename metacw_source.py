"""Public MetaCW HTML adapter. No private API, login, search endpoint or NiaDB request."""
from pathlib import Path
from urllib.parse import urlsplit,urljoin
import json,re,time,threading,urllib.request,urllib.error,hashlib,io
from public_markup import Tree,Node,cells,number
from public_http import open_catalog_request
from quest_references import normalized
BASE='https://metacw.com'
PROVIDER='MetaCW'
MIN_INTERVAL=10
MAX_AGE=7*86400
_NETWORK_LOCK=threading.RLock()
_LAST_REQUEST=0.0
_BLOCKED=False

def identity(link,kind):
    href=link.attrs.get('href','') if link else ''
    match=re.fullmatch('/db/'+kind+r'/([0-9]+)',href)
    return str(int(match[1])) if match else None

def map_id(value):
    if not str(value).isdigit() or not 0<int(value)<1000000000:raise ValueError('Invalid map identity')
    return str(int(value)).zfill(9)

def validate_page(tree,kind,expected):
    canonical=tree.first('link',rel='canonical')
    if not canonical or canonical.attrs.get('href')!=BASE+'/db/'+kind+'/'+str(int(expected)):raise ValueError('Provider page identity mismatch')
    heading=tree.first('h1')
    if not heading or not heading.text():raise ValueError('Provider page title missing')
    return heading.text()

def parse_quests(html):
    root=Tree(html).root;out={}
    for row in root.all('tr'):
        if 'data-hay' not in row.attrs:continue
        cs=cells(row)
        if len(cs)!=5:continue
        link=next((a for a in cs[0].all('a') if identity(a,'quest')),None)
        qid=identity(link,'quest')
        if not qid:continue
        level=number(cs[1].text());exp=number(cs[3].text(),0);mesos=number(cs[4].text(),0)
        if level is None or not 1<=level<=250:raise ValueError('Invalid quest level')
        name=link.text();parent=next((span.text() for span in cs[0].all('span') if span.has('hide-m')),None)
        npc=next((a for a in cs[2].all('a') if identity(a,'npc')),None)
        value=dict(id=qid,name=name,parent=parent,npc=npc.text() if npc else None,levelMin=level,exp=exp,mesos=mesos,
                   need=[],get=[],objectives_loaded=False,requirements_loaded=False,source='metacw',source_url=BASE+'/db/quest/'+qid)
        if qid in out and out[qid]!=value:raise ValueError('Conflicting quest identities')
        out[qid]=value
    if len(out)<100:raise ValueError('Incomplete quest index; previous data retained')
    return out

def parse_quest(html,qid):
    root=Tree(html).root;name=validate_page(root,'quest',qid)
    q=dict(id=str(qid),name=name,need=[],get=[],requiresAll=[],objectives_loaded=True,requirements_loaded=True,source='metacw',source_url=BASE+'/db/quest/'+str(qid))
    npc_rows=[]
    for row in root.all('tr'):
        cs=cells(row)
        if len(cs)!=2 or cs[0].tag!='th':continue
        label=cs[0].text();body=cs[1]
        if label=='Level':q['levelMin']=number(body.text().rstrip('+'))
        if label in ('Start','Complete with'):
            npc=next((a for a in body.all('a') if identity(a,'npc')),None)
            spot=next((a for a in body.all('a') if identity(a,'map')),None)
            if npc:
                key='npc' if label=='Start' else 'completeNpc';q[key]=npc.text()
                if spot:npc_rows.append(dict(id=identity(npc,'npc'),name=npc.text(),maps=[dict(mapId=map_id(identity(spot,'map')),mapName=spot.text(),displayMapName=spot.text())]))
        if label=='Requires':q['requiresAll']=[identity(a,'quest') for a in body.all('a') if identity(a,'quest')]
        if label=='Event period':q['event_period']=body.text();q['endDate']=body.text().split('–')[-1].strip()
    for div in root.all('div'):
        if not div.has('statbox'):continue
        for part in div.children:
            if not isinstance(part,Node):continue
            label=part.first('small');value=part.first('b')
            if label and value:
                if label.text()=='EXP reward':q['exp']=number(value.text(),0)
                elif label.text()=='Mesos':q['mesos']=number(value.text(),0)
                elif label.text()=='Fame':q['fame']=number(value.text(),0)
    goals=root.first(id='goals')
    if goals:
        for row in goals.all('tr'):
            cs=cells(row)
            if len(cs)!=3:continue
            count=number(cs[2].text().lstrip('×x '))
            mob=next((a for a in cs[1].all('a') if identity(a,'mob')),None)
            item=next((a for a in cs[1].all('a') if identity(a,'item')),None)
            target=mob or item
            if not target or count is None or not 1<=count<=100000:raise ValueError('Unknown objective structure; old quest retained')
            goal=dict(name=('Defeat ' if mob else '')+target.text(),count=count)
            goal['mobId' if mob else 'itemId']=int(identity(target,'mob' if mob else 'item'))
            spot=next((a for a in cs[1].all('a') if identity(a,'map')),None)
            if spot:goal['source_map']=dict(mapId=map_id(identity(spot,'map')),mapName=spot.text())
            q['need'].append(goal)
    rewards=root.first(id='rewards')
    if rewards:
        for link in rewards.all('a'):
            item=identity(link,'item')
            if not item or not link.has('ritem'):continue
            bold=link.first('b');match=re.search(r'×\s*([0-9,]+)',link.text())
            if bold:q['get'].append(dict(name=bold.text(),count=int(match[1].replace(',','')) if match else 1,itemId=int(item)))
    chain=root.first(id='chain')
    if chain:
        heading=next((n for n in chain.all('div') if n.has('box-h')),None)
        if heading:q['parent']=heading.text(skip=('small',)).removeprefix('Quest line:').strip()
    story=root.first(id='story')
    if story:q['description']='\n'.join(n.text() for n in story.all('p') if n.first('small') and n.first('small').text() in ('In progress','Completed'))[:10000]
    if q.get('levelMin') is None:raise ValueError('Quest metadata incomplete')
    q.setdefault('exp',0);q.setdefault('mesos',0)
    if len(q['requiresAll'])==1:q['requires']=q['requiresAll'][0]
    return dict(quest=q,npcs=npc_rows)

def parse_maps(html):
    out={};root=Tree(html).root
    for link in root.all('a'):
        ident=identity(link,'map')
        if not ident or not link.has('mapcard'):continue
        name=next((n.text() for n in link.all('span') if n.has('nm')),None)
        if not name:raise ValueError('Map index title missing')
        key=map_id(ident);out[key]=dict(id=key,name=name,displayName=name,source='metacw',source_url=BASE+'/db/map/'+ident)
    if len(out)<100:raise ValueError('Incomplete map index')
    return out

def parse_map(html,mid):
    root=Tree(html).root;raw=str(int(mid));name=validate_page(root,'map',raw)
    view=next((n for n in root.all('div') if n.has('mapview')),None)
    image=view.first('img') if view else None
    if not image:raise ValueError('Map image missing')
    width,height=number(image.attrs.get('width','')),number(image.attrs.get('height',''))
    src=image.attrs.get('src','')
    if not width or not height or not re.fullmatch(r'/static/gd/map/'+raw+r'\.(?:webp|png)',src):raise ValueError('Map image identity/size invalid')
    detail=dict(id=map_id(mid),name=name,minimapWidth=width,minimapHeight=height,miniMapCenterX=0,miniMapCenterY=0,hasMinimapImage=True,
                portals=[],npcs=[],spawns=[],monsters=[],source='metacw',source_url=BASE+'/db/map/'+raw)
    for marker in view.all('a'):
        if not marker.has('mk'):continue
        style=marker.attrs.get('style','');x=re.search(r'left:([0-9.]+)%',style);y=re.search(r'top:([0-9.]+)%',style)
        if not x or not y:continue
        px,py=float(x[1]),float(y[1])
        if not (0<=px<=100 and 0<=py<=100):raise ValueError('Map marker outside image')
        destination=identity(marker,'map');npc=identity(marker,'npc')
        if destination:
            title=marker.attrs.get('title','').replace('Hidden portal to ','').removeprefix('To ')
            detail['portals'].append(dict(name='metacw-exit-'+destination+'-'+str(len(detail['portals'])),type=1 if marker.has('hidden') else 2,x=px/100*width,y=py/100*height,toMapId=map_id(destination),toMapName=title or destination))
        elif npc:detail['npcs'].append(dict(id=npc,name=marker.attrs.get('title',marker.text()),x=px/100*width,y=py/100*height))
    mobs=root.first(id='monsters')
    if mobs:
        for row in mobs.all('tr'):
            cs=cells(row)
            if len(cs)!=6:continue
            link=next((a for a in cs[1].all('a') if identity(a,'mob')),None)
            if link:detail['monsters'].append(dict(id=identity(link,'mob'),name=link.text(),count=number(cs[5].text(),0)))
    detail['connectedMaps']=[dict(mapId=p['toMapId'],mapName=p['toMapName']) for p in detail['portals']]
    return dict(detail=detail,image_url=BASE+src,image_size=[width,height])

def parse_npcs(html):
    out={};root=Tree(html).root
    for row in root.all('tr'):
        cs=cells(row)
        if 'data-hay' not in row.attrs or len(cs)!=4:continue
        link=next((a for a in cs[1].all('a') if identity(a,'npc')),None)
        if not link:continue
        ident=identity(link,'npc');spots=[]
        for a in cs[2].all('a'):
            mid=identity(a,'map')
            if mid:spots.append(dict(mapId=map_id(mid),mapName=a.text(),displayMapName=a.text()))
        out[ident]=dict(id=ident,name=link.text(),displayName=link.text(),maps=spots,source='metacw')
    if len(out)<50:raise ValueError('Incomplete NPC index')
    return out

def parse_mobs(html):
    out={};root=Tree(html).root
    for row in root.all('tr'):
        cs=cells(row)
        if 'data-hay' not in row.attrs or len(cs)!=8:continue
        link=next((a for a in cs[1].all('a') if identity(a,'mob')),None)
        if not link:continue
        ident=int(identity(link,'mob'));level,hp,exp=(number(cs[i].text()) for i in (2,3,5))
        if any(v is None or v<0 for v in (level,hp,exp)):raise ValueError('Invalid monster statistics')
        out[ident]=dict(id=ident,name=link.text(),display=link.text(),level=level,hp=hp,exp=exp,source='metacw')
    if len(out)<50:raise ValueError('Incomplete monster index')
    return out

def parse_mob_drops(html,mid):
    root=Tree(html).root;name=validate_page(root,'mob',str(int(mid)))
    section=root.first(id='drops')
    if section is None:raise ValueError('Drop section missing from provider page')
    items={}
    for row in section.all('tr'):
        cs=cells(row)
        if len(cs)!=4:continue
        link=next((a for a in cs[1].all('a') if identity(a,'item')),None)
        if not link:continue
        key=identity(link,'item');title=link.text()
        if not title:raise ValueError('Drop item name missing')
        value=dict(id=key,name=title,kind=cs[2].text(),url=BASE+'/db/item/'+key)
        if key in items and items[key]!=value:raise ValueError('Conflicting drop item')
        items[key]=value
    if not items and not re.search(r'no .*drops|drops\s*\(0\)',section.text(),re.I):raise ValueError('Unrecognized drop table')
    return dict(id=str(int(mid)),name=name,items=list(items.values()),source_url=BASE+'/db/mob/'+str(int(mid)),notice='Player-reported drops; list may be incomplete. Drop rates unknown.')

class PublicSourcePaused(urllib.error.URLError):pass

class MetaCW:
    """Validated atomic snapshots; network is explicit and always off the UI thread."""
    def __init__(self,directory):
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.index=None;self.status='No saved MetaCW index';self._lock=threading.RLock();self._stamps={}
        self.denied=(self.directory/'access-paused.json').is_file()
        self.load_cached()
    @property
    def available(self):return bool(self.index)
    def _write(self,key,payload):
        payload=json.loads(json.dumps(payload,ensure_ascii=False))
        raw=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
        envelope=dict(schema=1,provider='MetaCW',fetched_at=time.time(),sha256=hashlib.sha256(raw).hexdigest(),payload=payload)
        path=self.directory/(key+'.json');temporary=self.directory/(key+'.tmp-'+str(threading.get_ident()))
        with self._lock:
            if path.is_file():
                try:
                    self._read_file(path)
                    (self.directory/(key+'.previous.json')).write_bytes(path.read_bytes())
                except (ValueError,OSError,KeyError,TypeError):pass
            temporary.write_text(json.dumps(envelope,ensure_ascii=False),encoding='utf-8');temporary.replace(path)
        return payload
    def _read_file(self,path):
        envelope=json.loads(path.read_text(encoding='utf-8'))
        if envelope.get('schema')!=1 or envelope.get('provider')!='MetaCW':raise ValueError('Invalid source snapshot')
        raw=json.dumps(envelope['payload'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
        if hashlib.sha256(raw).hexdigest()!=envelope['sha256']:raise ValueError('Source snapshot checksum mismatch')
        stamp=envelope.get('fetched_at')
        if not isinstance(stamp,(int,float)) or not 0<stamp<=time.time()+300:raise ValueError('Invalid source timestamp')
        self._stamps[path.stem.removesuffix('.previous')]=stamp
        return envelope['payload']
    def _read(self,key):
        for path in (self.directory/(key+'.json'),self.directory/(key+'.previous.json')):
            try:return self._read_file(path)
            except (ValueError,OSError,KeyError,TypeError):pass
        return None
    def load_cached(self):
        value=self._read('index')
        try:
            if not value or len(value['quests'])<100 or len(value['maps'])<100:raise ValueError('Incomplete source snapshot')
            for qid,q in value['quests'].items():
                if not qid.isdigit() or q['id']!=qid or not isinstance(q['name'],str) or not q['name']:raise ValueError('Invalid quest identity')
                if not 1<=q['levelMin']<=250:raise ValueError('Invalid quest level')
            value['monsters']={int(k):v for k,v in value.get('monsters',{}).items()}
            self.index=value;self.status='Saved MetaCW data'
        except (ValueError,KeyError,TypeError):self.index=None
        return self.index
    def _request(self,url,binary=False):
        global _LAST_REQUEST
        from urllib.robotparser import RobotFileParser
        parsed=urlsplit(url)
        if parsed.scheme!='https' or parsed.netloc!='metacw.com' or parsed.query or parsed.fragment:raise ValueError('Unexpected source address')
        allowed=bool(re.fullmatch(r'/db/(?:quests|maps|npcs|mobs|(?:quest|map|npc|mob|item)/[0-9]+)',parsed.path) or re.fullmatch(r'/static/gd/(?:map|npc|mob|item)/[0-9]+\.(?:webp|png|gif)',parsed.path) or parsed.path=='/robots.txt')
        if not allowed:raise ValueError('Only documented public HTML and assets are used')
        if self.denied:raise PublicSourcePaused('MetaCW access paused after a provider refusal')
        with _NETWORK_LOCK:
            robots_path=self.directory/'robots.txt'
            if parsed.path!='/robots.txt' and not robots_path.is_file():
                robots_path.write_text(self._request(BASE+'/robots.txt'),encoding='utf-8')
            if parsed.path!='/robots.txt':
                rules=RobotFileParser();rules.parse(robots_path.read_text(encoding='utf-8').splitlines())
                if not rules.can_fetch('UmbraleCompanion',url):raise PublicSourcePaused('MetaCW disallows this address')
            pause=MIN_INTERVAL-(time.monotonic()-_LAST_REQUEST)
            if pause>0:time.sleep(pause)
            request=urllib.request.Request(url,headers={'User-Agent':'UmbraleCompanion/3.44 (+https://github.com/Bejerano1996/MapleCompanion)','Accept':'image/*' if binary else 'text/html,text/plain'})
            try:
                with open_catalog_request(request,timeout=25) as response:
                    data=response.read(20000001)
                if len(data)>20000000:raise ValueError('Provider response too large')
                return data if binary else data.decode('utf-8')
            except urllib.error.HTTPError as error:
                if error.code in (401,403,429):
                    self.denied=True
                    (self.directory/'access-paused.json').write_text(json.dumps(dict(code=error.code,time=time.time())),encoding='utf-8')
                raise
            finally:_LAST_REQUEST=time.monotonic()
    def refresh(self):
        value=dict(quests=parse_quests(self._request(BASE+'/db/quests')),maps=parse_maps(self._request(BASE+'/db/maps')),
                   npcs=parse_npcs(self._request(BASE+'/db/npcs')),monsters=parse_mobs(self._request(BASE+'/db/mobs')))
        self._write('index',value);self.load_cached();self.status='MetaCW data updated';return self.index
    def cached_quest(self,qid):
        value=self._read('quest-'+str(qid))
        try:
            q=value['quest']
            if q['id']!=str(qid) or not isinstance(q['need'],list):return None
            for need in q['need']:
                if not isinstance(need['name'],str) or not 1<=need['count']<=100000:return None
            return {**value,'quest':{**q,'_source_fetched_at':self._stamps.get('quest-'+str(qid),0)}}
        except (KeyError,TypeError,ValueError):return None
    def quest(self,qid):
        if not str(qid).isdigit() or not self.available or str(qid) not in self.index['quests']:raise ValueError('Quest absent from current source index')
        cached=self.cached_quest(qid)
        if cached and time.time()-self._stamps.get('quest-'+str(qid),0)<MAX_AGE:return cached
        value=parse_quest(self._request(BASE+'/db/quest/'+str(qid)),str(qid))
        if normalized(value['quest']['name'])!=normalized(self.index['quests'][str(qid)]['name']):raise ValueError('Quest title changed; refresh index first')
        return self._write('quest-'+str(qid),value)
    def cached_map(self,mid):return self._read('map-'+map_id(mid))
    def mob_drops(self,mid):
        if not str(mid).isdigit() or not 0<int(mid)<1000000000:raise ValueError('Invalid monster identity')
        key='mob-drops-'+str(int(mid));cached=self._read(key)
        if cached and cached.get('id')==str(int(mid)) and time.time()-self._stamps.get(key,0)<MAX_AGE:return cached
        value=parse_mob_drops(self._request(BASE+'/db/mob/'+str(int(mid))),mid)
        return self._write(key,value)
    def image_pair(self,mid):
        from PIL import Image
        key=map_id(mid)
        with self._lock:
            value=self.cached_map(key)
            if not value:return None
            filename=value.get('image_file','')
            if not re.fullmatch(r'map-'+key+r'-[a-f0-9]{16}\.png',filename):return None
            path=self.directory/filename
            try:
                stat=path.stat();stamp=(stat.st_mtime_ns,stat.st_size,value['image_sha256'])
                valid=getattr(self,'_image_valid',{})
                if valid.get(filename)!=stamp:
                    if hashlib.sha256(path.read_bytes()).hexdigest()!=value['image_sha256']:return None
                    with Image.open(path) as image:
                        if list(image.size)!=value['image_size']:return None
                        image.verify()
                    self._image_valid={**valid,filename:stamp}
                return str(path),value['detail']
            except (OSError,ValueError,KeyError):return None

    def minimap(self,mid):
        from PIL import Image
        pair=self.image_pair(mid)
        if pair:return pair
        key=map_id(mid);value=self.cached_map(key)
        if not value:value=parse_map(self._request(BASE+'/db/map/'+str(int(mid))),key)
        raw=self._request(value['image_url'],binary=True)
        with Image.open(io.BytesIO(raw)) as image:
            if list(image.size)!=value['image_size'] or image.width*image.height>40000000:raise ValueError('Map image size does not match its page')
            buffer=io.BytesIO();image.convert('RGBA').save(buffer,format='PNG')
        data=buffer.getvalue();digest=hashlib.sha256(data).hexdigest()
        filename='map-'+key+'-'+digest[:16]+'.png';path=self.directory/filename
        if not path.is_file():
            temporary=path.with_suffix('.tmp');temporary.write_bytes(data);temporary.replace(path)
        # Commit geometry and its immutable image together. No half-new pair is visible.
        self._write('map-'+key,{**value,'image_file':filename,'image_sha256':digest})
        return str(path),value['detail']

    def merge(self,db):
        if not self.available:return
        old=dict(db.quests);quests={key:{**q,'legacy_only':True} for key,q in old.items() if key not in self.index['quests']}
        for key,record in self.index['quests'].items():
            prior=old.get(key,{})
            same=normalized(prior.get('name',''))==normalized(record['name'])
            same_chain=normalized(str(prior.get('parent') or ''))==normalized(str(record.get('parent') or ''))
            q={**(prior if same else {}),**record,'_source_fetched_at':self._stamps.get('index',0)}
            if same:
                q['need']=prior.get('need',[]);q['get']=prior.get('get',[])
                q['objectives_loaded']=prior.get('objectives_loaded',True)
                q['requirements_loaded']=prior.get('requirements_loaded',True) and same_chain
            detail=self.cached_quest(key)
            if detail:q.update(detail['quest'])
            if prior.get('need') and [(x.get('name'),x.get('mobId'),x.get('itemId')) for x in prior['need']] != [(x.get('name'),x.get('mobId'),x.get('itemId')) for x in q['need']]:q['_prior_need']=prior['need']
            quests[key]=q
        maps=dict(db.maps)
        for key,record in self.index['maps'].items():maps[key]={**maps.get(key,{}),**record}
        npcs=dict(db.npcs)
        by_name={}
        for n in self.index.get('npcs',{}).values():by_name.setdefault(n['name'].casefold(),[]).append(n)
        for name,rows in by_name.items():
            if len(rows)==1:npcs[name]={**npcs.get(name,{}),**rows[0]}
        for key in quests:
            detail=self.cached_quest(key)
            for n in (detail or {}).get('npcs',[]):npcs[n['name'].casefold()]={**npcs.get(n['name'].casefold(),{}),**n}
        mobs=dict(db.monsters)
        for key,row in self.index.get('monsters',{}).items():mobs[key]={**mobs.get(key,{}),**row}
        db.quests,db.maps,db.npcs,db.monsters=quests,maps,npcs,mobs
        db.map_data={key:{**row,'name':maps.get(key,{}).get('displayName',row.get('name'))} for key,row in db.map_data.items()}
        for path in self.directory.glob('map-*.json'):
            if path.stem.endswith('.previous'):continue
            pair=self.image_pair(path.stem[4:])
            if pair:db.map_data={**db.map_data,pair[1]['id']:pair[1]}
        db.__dict__.pop('_links',None)
