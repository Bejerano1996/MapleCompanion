"""Own-widget detail synchronization. No game capture/input or network."""
import sys,tempfile,json,os,tkinter as tk
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
from unittest.mock import patch
import time
app.App.sync_from_game=lambda *a,**k:None
app.App.prefetch=lambda *a,**k:None
app.App.fetch_rank_guide=lambda *a,**k:None
class NoHotkey:
    def __init__(self,*a,**k):pass
    def start(self):pass
app.HotkeyThread=NoHotkey

def descendants(w):
    for child in w.winfo_children():
        yield child
        yield from descendants(child)
def result():
    return dict(quests=['10200','10601'],progress={'10601':{0:0,1:58}},tracked=[],active_details=['10601'],map=None,window=True,
                auto=True,full=True,regions=None,quest_window=True,notices=[],journal=dict(mode='in progress',visible=['10200','10601'],selected='10601',chain_title='Echoes of the Past'),
                detail_objectives={'10601':{0:dict(have=0,need=40),1:dict(have=58,need=25)}})
with tempfile.TemporaryDirectory(prefix='detail-ui-') as folder:
    app.STATE_FILE=os.path.join(folder,'state.json')
    Path(app.STATE_FILE).write_text(json.dumps(dict(active=['10200'],tracked=[],expanded='10200',auto_sync=False,auto_on_v2=True,map='010001000')),encoding='utf-8')
    root=tk.Tk();errors=[];root.report_callback_exception=lambda a,b,c:errors.append(str(b))
    a=app.App(root);a.db.load_indexes()
    a.state.update(active=['10200'],tracked=[],expanded='10200',progress={},done={})
    catalog_quest=a.db.quests['10601']
    for _ in range(3):a._on_synced(result())
    root.update()
    assert a.db.quests['10601']['need'][0]['count']==40
    assert catalog_quest['need'][0]['count']==50,'Shared cached catalog must remain unchanged'
    assert a.state['progress']['10601']=={'0':0,'1':58}
    assert a.done_steps('10601')=={1}
    assert a.state['expanded']=='10601'
    assert a.next_objective()[0]=='0/40 Raffle',a.next_objective()
    assert a.db.quests['10601']['name']=='Natural Adhesive'
    manual=result();manual['auto']=False;manual['quests'].append('80000');a._on_synced(manual)
    assert '80000' not in a.state['active'],'A prose-only title must not be imported by manual sync'
    texts=[str(w.cget('text')) for w in descendants(a.scroll.inner) if isinstance(w,tk.Label)]
    assert any('Echoes of the Past' in text and 'Natural Adhesive' in text for text in texts)
    a.save_state();saved=json.loads(Path(app.STATE_FILE).read_text(encoding='utf-8'))
    assert saved['game_quest_targets']['10601']['0']['count']==40
    a.db.load_indexes();assert a.db.quests['10601']['need'][0]['count']==50
    a.restore_game_targets();assert a.db.quests['10601']['need'][0]['count']==40
    # The explicit Sync/Reset workflow must apply the same accepted detail evidence.
    a.state.update(active=['10200'],tracked=[],expanded='10200',progress={},done={},game_quest_targets={},quest_labels={})
    a.db.load_indexes();a._reads.clear()
    a.resetting=dict(seen=[],tracked=set(),window_seen=False,idle=0,started=time.time(),was_collapsed=a.collapsed)
    stamp=time.monotonic()
    for i in range(4):
        with patch.object(app.time,'monotonic',return_value=stamp+i*2):a._on_reset_read(result())
    assert a.resetting is None
    assert a.db.quests['10601']['need'][0]['count']==40
    assert a.state['progress']['10601']=={'0':0,'1':58}
    assert a.next_objective()[0]=='0/40 Raffle'
    assert not errors,errors
    root.destroy()
print('PASS: untracked accepted detail reads 0/40 and 58/25; chain and step shown together; selected objective leads title row; catalog copy preserved; local targets survive reload.')
