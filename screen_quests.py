"""Local screen observations are separate from provider/game quest identities."""
import hashlib,re,time
from quest_references import normalized
from quest_details import PAIR
from screen_visibility import intersection
PREFIX=re.compile(r'^\s*([0-9][0-9,]*)(?:\s*[/|]\s*|\s+)([0-9][0-9,]*)\s+(.+?)\s*$')

def partial(text):return bool(re.search(r'(?:\.\.|…)\W*$',text))
def title_key(text):return normalized(text.rstrip('.… '))
def same_title(a,b):
    left,right=title_key(a),title_key(b)
    if left==right:return True
    if min(len(left),len(right))<10:return False
    return (partial(a) and right.startswith(left)) or (partial(b) and left.startswith(right))

def journal_rows(image,lines,journal):
    left,top,right,bottom=journal['list_box'];out=[];positions=[]
    for line in lines:
        text=line['text'].strip()
        if not (left+30<=line['x']<right-20 and top<line['y']<bottom) or len(title_key(text))<6:continue
        if any(abs(line['y']-y)<7 for y in positions):continue
        positions.append(line['y'])
        if sum(c.isalpha() or c.isspace() or c in "[]'().:-…" for c in text)/len(text)<.9:continue
        if re.search(r'\(\s*[0-9]+\s*\)\s*$',text) or PREFIX.match(text) or PAIR.search(text):continue
        # Unknown titles require agreement between OCR passes, not just repeated frames.
        if sum(title_key(other['text'])==title_key(text) and abs(other['y']-line['y'])<7 for other in lines)<2:continue
        # Category bars fill the whole list; selected quest rows start after the checkbox.
        y=int(line['y']+line['h']/2)
        if 0<=y<image.height:
            a=image.getpixel((max(0,int(left+3)),y))[:3];b=image.getpixel((min(image.width-1,int(right-3)),y))[:3]
            if max(a)<230 and max(b)<230 and sum(abs(x-z) for x,z in zip(a,b))<80:continue
        if not any(same_title(text,prior['name']) for prior in out):out.append(dict(name=text,counts=[],selected=False,origin='journal',mode=journal['mode'],partial=partial(text)))
    return out

def helper_rows(lines,size,exclusions=()):
    import sync
    headers=[line for line in lines if sync.helper_header_visible([line])]
    out=[]
    for header in headers[:2]:
        match=re.search(r'(\d+)\s*/\s*\d+',header['text']);expected=int(match[1]) if match else 5
        if expected==0:continue
        left=header['x']-12;right=min(size[0],left+max(300,header['h']*26));top=header['y']+header['h'];bottom=min(size[1],top+expected*120)
        candidates=[]
        for line in lines:
            if not(left<=line['x']<right and top<line['y']<bottom):continue
            if any(intersection((line['x'],line['y'],line['x']+line['w'],line['y']+line['h']),rect) for rect in exclusions):continue
            if not any(abs(line['y']-prior['y'])<5 and abs(line['x']-prior['x'])<25 for prior in candidates):candidates.append(line)
        current=None;last_y=top;count=0
        for line in sorted(candidates,key=lambda l:(round(l['y']/6),l['x'])):
            text=line['text'].strip();pair=PREFIX.match(text)
            if pair:
                have=int(pair[1].replace(',',''));need=int(pair[2].replace(',',''));name=pair[3].strip()
                if current and line['y']-last_y<=45 and 1<=need<=100000 and 0<=have<=1000000000 and len(normalized(name))>=3:
                    value=dict(name=name,have=have,need=need)
                    if value not in current['counts']:current['counts'].append(value)
                last_y=line['y'];continue
            if count>=expected:break
            if len(title_key(text))<6 or len(text)>180 or 'quest helper' in normalized(text):continue
            current=dict(name=text,counts=[],selected=False,origin='helper',mode='in progress',partial=partial(text));out.append(current);count+=1;last_y=line['y']
    return [row for row in out if row['counts']]

def extract(image,lines,journal,quests,covers=()):
    from quest_journal import unique_title
    rows=helper_rows(lines,image.size,tuple(covers)+((journal['window_box'],) if journal else ()))
    if journal:
        observed=journal_rows(image,lines,journal)
        # The blue detail header identifies the selected raw chain even without a catalog.
        left,top,right,bottom=journal['window_box'];list_right=journal['list_box'][2]
        headers=[line for line in lines if list_right<line['x']<right and top+40<line['y']<journal['list_box'][1]+90]
        for header in headers:
            text=header['text'].strip()
            if text.lower().startswith('o '):text=text[2:]
            hits=[row for row in observed if same_title(row['name'],text)]
            if len(hits)==1:hits[0]['selected']=True
        if journal.get('selected'):
            # A corroborated chain/step has a real provider record; do not duplicate it.
            observed=[row for row in observed if not (row['selected'] and journal.get('chain_title'))]
        if journal.get('detail_region'):
            region=journal['detail_region']
            for row in observed:
                if not row['selected']:continue
                counts=[]
                for line in lines:
                    if not(region[0]<=line['x']<region[2] and region[1]<=line['y']<region[3]):continue
                    if any(intersection((line['x'],line['y'],line['x']+line['w'],line['y']+line['h']),rect) for rect in covers):continue
                    pair=PAIR.search(line['text'])
                    if not pair:continue
                    name=line['text'][:pair.start()].strip();have=int(pair[1].replace(',','').upper().replace('O','0'));need=int(pair[2].replace(',',''))
                    if len(normalized(name))>=3 and 1<=need<=100000:
                        value=dict(name=name,have=have,need=need)
                        if value not in counts:counts.append(value)
                row['counts']=counts
        rows+=observed
    merged=[]
    for row in rows:
        if unique_title(row['name'],quests):continue
        hits=[prior for prior in merged if same_title(prior['name'],row['name'])]
        if len(hits)==1:
            prior=hits[0]
            if len(title_key(row['name']))>len(title_key(prior['name'])):prior['name']=row['name'];prior['partial']=row['partial']
            prior['selected']=prior['selected'] or row['selected']
            for count in row['counts']:
                if count not in prior['counts']:prior['counts'].append(count)
        else:merged.append(dict(row,counts=list(row['counts'])))
    return merged

class Tracker:
    def __init__(self):self.pending={};self.focus=None;self.context=None
    def feed(self,rows,state,now,generation=0,journal=None):
        context=generation
        if self.context!=context:self.pending={};self.context=context
        records=state.setdefault('screen_quests',{});seen=set();changed=False
        for row in rows:
            if row.get('mode') not in ('in progress','available'):continue
            hits=[key for key,record in records.items() if same_title(record['name'],row['name'])]
            key=hits[0] if len(hits)==1 else 'observed-'+hashlib.sha256(title_key(row['name']).encode()).hexdigest()[:16]
            seen.add(key)
            counts=sorted(row['counts'],key=lambda c:normalized(c['name']))
            # Conflicting OCR counters for one objective do not establish progress.
            names=[normalized(c['name']) for c in counts]
            if len(names)!=len(set(names)):continue
            identity=(row['mode'],tuple((c['name'],c['have'],c['need']) for c in counts))
            prior=self.pending.get(key)
            streak=prior[2]+1 if prior and prior[0]==identity and 0<=now-prior[1]<=10 else 1
            self.pending[key]=(identity,now,streak)
            if streak<2:continue
            value=dict(row,counts=counts,status='available' if row['mode']=='available' else 'active',ready=bool(counts) and streak>=3 and all(c['have']>=c['need'] for c in counts),seen_at=time.time())
            previous=records.get(key)
            if previous and previous.get('counts') and not counts:
                value['prior_counts']=previous['counts']
            changed=changed or previous is None or any(previous.get(k)!=value.get(k) for k in ('name','counts','status','ready','selected'))
            records[key]=value
            if row['selected'] and value['status']=='active':self.focus=key
        self.pending={key:value for key,value in self.pending.items() if key in seen}
        # A verified scrolled view parks observations, never declares them completed.
        if journal and journal.get('mode')=='in progress':
            marker=('journal',)
            prior=getattr(self,'_journal',None);signature=tuple(sorted(seen))
            streak=prior[2]+1 if prior and prior[0]==signature and 0<=now-prior[1]<=10 else 1
            self._journal=(signature,now,streak)
            if streak>=2:
                for key,record in records.items():
                    if key not in seen and record.get('status')=='active':record['status']='unconfirmed';changed=True
        else:self._journal=None
        if journal and journal.get('selected'):self.focus=None
        return changed
