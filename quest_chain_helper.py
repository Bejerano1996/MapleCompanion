"""Corroborate an incomplete Helper title with a visible accepted chain."""
import re
from quest_references import normalized
from screen_visibility import intersection

def chain_helper_matches(lines,journal,quests,covers=()):
 if not journal or journal.get('mode')!='in progress':return set()
 left,top,right,bottom=journal['list_box']
 parents={normalized(l['text']) for l in lines if left<=l['x']<right-20 and top<l['y']<bottom}
 headers=[l for l in lines if re.fullmatch(r'quest\s*helper\s*\(?\d+\s*/\s*\d+\)?',l['text'].strip(),re.I)]
 matches=set()
 for header in headers:
  for line in lines:
   if not(header['x']-12<=line['x']<header['x']+320 and header['y']+header['h']<line['y']<header['y']+390):continue
   if any(intersection((line['x'],line['y'],line['x']+line['w'],line['y']+line['h']),c) for c in covers):continue
   text=normalized(line['text']);words=[w for w in text.split() if w not in ('the','a','of','in','to')]
   if len(words)<2 or any(w.isdigit() for w in words):continue
   candidates=[]
   for key,q in quests.items():
    parent=normalized(q.get('parent') or '')
    if not parent or parent not in parents:continue
    title=normalized(q['name'])
    # A complete suffix preserves distinctive words; never infer a stage from its chain alone.
    suffix=' '.join(words)
    if title.endswith(suffix) and len(suffix)>=7:candidates.append(key)
   if len(candidates)==1:matches.add(candidates[0])
 return matches

