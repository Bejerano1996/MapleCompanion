"""Read the visible quest-journal tab; never infer hidden or scrolled-off entries."""
import re
from quest_references import normalized, aliases


def unique_title(text, quests):
    import sync
    exact=[identity for identity,row in quests.items() if normalized(text) in aliases(row['name'])]
    if exact:return exact[0] if len(exact)==1 else None
    scores=sorted(((sync.title_score(text,row['name'],.9),identity) for identity,row in quests.items()),reverse=True)
    if scores and scores[0][0]>=.9 and (len(scores)==1 or scores[0][0]-scores[1][0]>=.08):return scores[0][1]
    return None


def _red_share(image,line):
    x,y,w,h=(line[k] for k in ('x','y','w','h'))
    crop=image.crop((max(0,int(x-5)),max(0,int(y-4)),min(image.width,int(x+w+5)),min(image.height,int(y+h+5)))).convert('RGB')
    pixels=list(crop.getdata())
    return sum(r>120 and r>g*1.35 and r>b*1.25 for r,g,b in pixels)/max(1,len(pixels))


def read_journal(image,lines,quests,covers=(),db=None):
    """Require the three tabs, one visibly red selected tab, and a journal footer.

    Returns visible IDs only. Absence is not proof of quest completion.
    """
    from screen_visibility import intersection
    tabs=[]
    for line in lines:
        text=normalized(line['text'])
        from difflib import SequenceMatcher
        if len(text)>=6 and ' ' not in text and SequenceMatcher(None,text,'available').ratio()>=.8:text='available'
        if text in ('available','in progress','completed'):tabs.append((text,line))
        elif text=='available in progress completed':
            for name,start,end in [('available',0,.31),('in progress',.32,.65),('completed',.66,1)]:
                tabs.append((name,{**line,'x':line['x']+line['w']*start,'w':line['w']*(end-start)}))
    # Windows OCR can omit both white-on-red In Progress and gray Completed.
    # Recover their regular tab geometry only when Available and the QUEST frame
    # header are independently read and exactly one red tab is visible.
    for name,first in list(tabs):
        if name!='available':continue
        headers=[line for line in lines if normalized(line['text'])=='quest' and
                 0<first['y']-line['y']<70 and abs(line['x']-first['x'])<100]
        if not headers:continue
        center=first['x']+first['w']/2
        y0=max(0,int(first['y']-3));y1=min(image.height,int(first['y']+first['h']+3))
        columns=[]
        for x in range(max(0,int(first['x']-50)),min(image.width,int(first['x']+first['w']*7))):
            pixels=[image.getpixel((x,y))[:3] for y in range(y0,y1)]
            if sum(r>120 and r>g*1.35 and r>b*1.25 for r,g,b in pixels)/max(1,len(pixels))>.35:columns.append(x)
        if not columns:continue
        groups=[]
        for x in columns:
            if not groups or x-groups[-1][-1]>7:groups.append([x])
            else:groups[-1].append(x)
        groups=[g for g in groups if max(35,first['w']*.65)<=g[-1]-g[0]+1<=first['w']*3]
        if len(groups)!=1:continue
        width=groups[0][-1]-groups[0][0]+1
        step=width+max(3,width*.05)
        midpoint=(groups[0][0]+groups[0][-1])/2
        index=round((midpoint-center)/step)
        if index not in (0,1,2) or abs(midpoint-(center+index*step))>.25*step:continue
        for i,label in enumerate(('available','in progress','completed')):
            if not any(n==label and abs(l['y']-first['y'])<first['h'] for n,l in tabs):
                tabs.append((label,{**first,'x':first['x']+i*step}))
    for name,first in tabs:
        if name!='available':continue
        row={name:first}
        for label,other in tabs:
            if abs(other['y']-first['y'])<=max(first['h'],other['h']) and other['x']>=first['x']:row.setdefault(label,other)
        if set(row)!= {'available','in progress','completed'}:continue
        if not row['available']['x']<row['in progress']['x']<row['completed']['x']:continue
        selected=[label for label,line in row.items() if _red_share(image,line)>=.12]
        if len(selected)!=1:continue
        right=row['completed']['x']+row['completed']['w']+25
        left=max(0,first['x']-15);top=max(line['y']+line['h'] for line in row.values())+4
        def footer_label(text):
            text=normalized(text)
            if text.startswith('forfeit') and len(text.removeprefix('forfeit').strip())<=2:return 'forfeit'
            return text
        footers=[line for line in lines if footer_label(line['text']) in ('details','forfeit') and line['y']>top+120 and
                 ((footer_label(line['text'])=='details' and left<=line['x']<right) or
                  (footer_label(line['text'])=='forfeit' and right<line['x']<right+700))]
        if not footers:continue
        footer=min(footers,key=lambda line:line['y']);bottom=footer['y']-4
        box=(left,top,right,bottom)
        if any(intersection(box,cover) for cover in covers):continue
        visible=[]
        for line in lines:
            if left<=line['x']<right-20 and top<line['y']<bottom:
                identity=unique_title(line['text'],quests)
                if identity and identity not in visible:visible.append(identity)
        mode=selected[0]
        detail=None
        if mode=='in progress' and any(footer_label(line['text'])=='forfeit' for line in footers):
            for line in lines:
                if right<line['x']<right+500 and first['y']<line['y']<first['y']+85:
                    candidate=unique_title(line['text'],quests)
                    if candidate in visible:detail=candidate;break
        # Bind a game's chain title to its exact current step only when the selected
        # blue list row and blue detail header agree and matching counters corroborate it.
        full_right=max(right,max((line['x']+line['w']+20 for line in footers),default=right))
        headings=[line for line in lines if normalized(line['text'])=='quest summary' and
                  right<line['x']<full_right and top<line['y']<bottom]
        detail_region=None;chain_title=None
        if mode=='in progress' and headings and any(footer_label(line['text'])=='forfeit' for line in footers):
            heading=headings[0]
            detail_region=(heading['x']-15,heading['y']+heading['h'],full_right-15,bottom)
            if not detail and db is not None:
                def blue(line):
                    x,y,w,h=(line[k] for k in ('x','y','w','h'))
                    pixels=list(image.crop((int(x-3),int(y-2),int(x+w+3),int(y+h+2))).convert('RGB').getdata())
                    return sum(b>80 and b>r*1.25 and g>r*1.1 for r,g,b in pixels)/max(1,len(pixels))>.15
                rows=[line for line in lines if left<=line['x']<right and top<line['y']<bottom and blue(line)]
                headers=[line for line in lines if right<line['x']<full_right and first['y']<line['y']<first['y']+85 and blue(line)]
                matched=[]
                for row_line in rows:
                    name=normalized(row_line['text'])
                    if len(name)<8:continue
                    for header in headers:
                        title=normalized(header['text'])
                        if title==name or (title.endswith(' '+name) and len(title)-len(name)<=2):matched.append(row_line['text'])
                if matched:
                    from quest_details import readings
                    candidates=set()
                    for line in lines:
                        if not (right<line['x']<full_right and heading['y']+heading['h']<line['y']<bottom):continue
                        for identity,quest in quests.items():
                            if normalized(line['text']) in aliases(quest['name']) and readings(lines,quest,db,detail_region,covers):candidates.add(identity)
                    if len(candidates)==1:
                        detail=next(iter(candidates));chain_title=matched[0]
                        if detail not in visible:visible.append(detail)
        # Filtering this rectangle out of helper OCR avoids counting journal offers as live quests.
        return dict(mode=mode,visible=visible,selected=detail,chain_title=chain_title,detail_region=detail_region,list_box=box,complete_frame=True,
                    window_box=(max(0,left-20),max(0,first['y']-60),full_right,footer['y']+footer['h']+12))
    return None
