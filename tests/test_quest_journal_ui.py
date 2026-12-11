"""Own-window journal integration: no game capture, global input or network."""
import sys,tempfile,json,os,tkinter as tk
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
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

def result(mode,identity):
    return dict(quests=[identity],progress={},tracked=[],active_details=[],map=None,window=True,
                auto=True,full=True,regions=None,quest_window=True,notices=[],journal=dict(mode=mode,visible=[identity]))
with tempfile.TemporaryDirectory(prefix='journal-ui-') as folder:
    app.STATE_FILE=os.path.join(folder,'state.json')
    Path(app.STATE_FILE).write_text(json.dumps(dict(active=['10621'],tracked=[],expanded='10621',progress={'10621':{'0':17}},auto_sync=False,auto_on_v2=True,map='010002000')),encoding='utf-8')
    root=tk.Tk();errors=[];root.report_callback_exception=lambda a,b,c:errors.append(str(b))
    a=app.App(root);a.db.load_indexes()
    a.state.update(active=['10621'],tracked=[],expanded='10621',progress={'10621':{'0':17}})
    for _ in range(2):a._on_synced(result('in progress','10200'))
    root.update()
    assert a.state['active']==['10200'],a.state['active']
    assert '10621' in a.state['unseen_quests'] and '10621' not in a.state['completed']
    assert a.state['progress']['10621']=={'0':17}
    assert 'Duskmander' not in a.next_objective()[0]
    for _ in range(2):a._on_synced(result('available','10611'))
    root.update()
    assert '10611' not in a.state['active']
    assert '10611' in a.state['observed_available_quests'] and a.state['suggest_open']
    texts=[str(w.cget('text')) for w in descendants(a.scroll.inner) if isinstance(w,tk.Label)]
    assert any('Seen in Available' in text for text in texts),texts
    r=result('available','10611');r['auto']=False;a._on_synced(r)
    assert '10611' not in a.state['active'],'Manual sync must not import an offer as accepted'
    r=result('completed','10611');r['auto']=False;a._on_synced(r)
    assert '10611' not in a.state['active'],'Completed history must not import as accepted'
    a.save_state();saved=json.loads(Path(app.STATE_FILE).read_text(encoding='utf-8'))
    assert saved['active']==['10200'] and saved['progress']['10621']=={'0':17}
    a.open_unseen_quests();root.update()
    assert not errors,errors
    root.destroy()
print('PASS: stale card parked; Arwen accepted; title row updated; Available offers shown but never auto-added; parked progress saved; recovery dialog opens.')
