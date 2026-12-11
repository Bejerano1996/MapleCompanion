"""Structured entry guidance corroborated by the in-game summary and retained guide.

No portal coordinates or unverified direct jump to the destination are invented.
"""
HOLLOW_QUEST='10611'
HOLLOW_DESTINATION='010006000'
HOLLOW_ENTRIES=(('010002071','Descend through the abyss at the bottom. On the Hollow side, walk west through Forgotten Entrance III, II, I and Primeval Forest III, II, I to town.'),
                ('010005054','Descend through the opening at the bottom right to enter the Hollow region.'))

def travel_entries(qid, maps):
    if qid!=HOLLOW_QUEST:return []
    return [(identity,text) for identity,text in HOLLOW_ENTRIES if identity in maps]

def map_mentions(text, maps):
    import re
    from quest_references import normalized
    haystack=' '+normalized(text)+' '
    found=[]
    for identity,record in maps.items():
        name=record.get('displayName') or record.get('name') or ''
        needle=normalized(name)
        if len(needle)>=7 and ' '+needle+' ' in haystack:
            found.append((haystack.index(' '+needle+' '),-len(needle),identity))
    return list(dict.fromkeys(identity for _,_,identity in sorted(found)))[:8]
