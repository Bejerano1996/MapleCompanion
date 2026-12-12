"""Bounded OCR detail crops and objective counters, independent of cached targets."""
import re
from quest_references import normalized
from screen_visibility import intersection

PAIR=re.compile(r'(?:^|\s)([0-9][0-9,]*|O)(?:\s*[/|]\s*|\s+[fF]\s+|\s+)([0-9][0-9,]*)\s*$',re.I)

def ocr_regions(lines,size):
    regions=[]
    for line in lines:
        if normalized(line['text'])!='quest summary':continue
        unit=max(.7,min(2,line['h']/22.5))
        x,y=line['x'],line['y']
        if any(abs(x-r[0]-25*unit)<20 and abs(y-r[1]-145*unit)<20 for r in regions):continue
        regions.append((max(0,int(x-25*unit)),max(0,int(y-145*unit)),min(size[0],int(x+405*unit)),min(size[1],int(y+405*unit))))
        if len(regions)==2:break
    return regions

def readings(lines,quest,db,region,covers=()):
    import sync
    names=sync.objective_names(quest,db)
    values={}
    for line in lines:
        x,y,w,h=(line[k] for k in ('x','y','w','h'))
        if not (region[0]<=x<region[2] and region[1]<=y<region[3]):continue
        if any(intersection((x,y,x+w,y+h),cover) for cover in covers):continue
        match=PAIR.search(line['text'])
        if not match:continue
        have=int(match[1].replace(',','').upper().replace('O','0'));need=int(match[2].replace(',',''))
        if not 1<=need<=100000 or not 0<=have<=1000000000:continue
        prefix=normalized(line['text'][:match.start()])
        scores=sorted(((sync._ratio(prefix,normalized(name),.9),i) for i,name in enumerate(names)),reverse=True)
        if not scores or scores[0][0]<.9 or (len(scores)>1 and scores[0][0]-scores[1][0]<.08):continue
        index=scores[0][1]
        if 'mobId' in (quest.get('need') or [])[index] and have>need:continue
        values.setdefault(index,set()).add((have,need))
    return {i:dict(have=next(iter(pairs))[0],need=next(iter(pairs))[1]) for i,pairs in values.items() if len(pairs)==1}


def cached_chain_agrees(quest,label):
    """A differently named observed chain cannot prove old cached prerequisites."""
    return not label or (isinstance(label,str) and normalized(label)==normalized(str(quest.get('parent') or '')))
