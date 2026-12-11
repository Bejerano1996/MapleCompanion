"""Prerequisite proof from actually accepted successors, never from suggestions."""
def required_ancestors(identities, quests):
    result=set()
    pending=list(identities)
    visited=set()
    while pending:
        identity=pending.pop()
        if identity in visited:continue
        visited.add(identity)
        quest=quests.get(identity,{})
        parents=quest.get('requiresAll') or ([quest['requires']] if quest.get('requires') else [])
        if not isinstance(parents,(list,tuple)):continue
        for parent in parents:
            if isinstance(parent,(str,int)) and parent in quests and parent not in identities:
                result.add(parent);pending.append(parent)
    return result
