"""Own-widget quest guidance checks. No game capture, global input or network."""
from pathlib import Path
import sys,tempfile,json,os,tkinter as tk
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
app.App.sync_from_game=lambda *a,**k:None
app.App.prefetch=lambda *a,**k:None
app.App.fetch_hint=lambda *a,**k:None
class NoHotkey:
    def __init__(self,*a,**k):pass
    def start(self):pass
app.HotkeyThread=NoHotkey
def descendants(w):
    for child in w.winfo_children():
        yield child
        yield from descendants(child)
with tempfile.TemporaryDirectory(prefix='quest-travel-ui-') as folder:
    app.STATE_FILE=os.path.join(folder,'state.json')
    Path(app.STATE_FILE).write_text(json.dumps(dict(active=['10611'],tracked=['10611'],expanded='10611',auto_sync=False,auto_on_v2=True,map='010002000')),encoding='utf-8')
    root=tk.Tk();errors=[];root.report_callback_exception=lambda a,b,c:errors.append(str(b))
    a=app.App(root);a.db.load_indexes();a.state.update(active=['10611'],tracked=['10611'],expanded='10611')
    body=tk.Frame(root);body.pack()
    commands=[];original_button=app.button
    def record_button(parent,text,command,**kwargs):
        if text.startswith('GPS to entrance:'):commands.append(command)
        return original_button(parent,text,command,**kwargs)
    app.button=record_button
    a.render_quest_guide(body,app.C['card'],'10611')
    app.button=original_button
    root.update()
    buttons=[w for w in descendants(body) if isinstance(w,tk.Label) and str(w.cget('text')).startswith('GPS to entrance:')]
    assert len(buttons)==2
    calls=[];a.start_route=lambda *args:calls.append(args)
    for command in commands:command()
    assert {x[1] for x in calls}=={'010002071','010005054'}
    assert not a.next_objective()[2]
    a.state.update(active=[],tracked=[],unseen_quests=['10611'],progress={'10611':{'0':7}})
    a.restore_unseen_quest('10611');root.update()
    assert a.state['active']==['10611'] and not a.state['unseen_quests']
    assert a.state['progress']['10611']=={'0':7}
    assert not errors,errors
    root.destroy()
print('PASS: two entrance buttons target known maps; travel is unfinished; parked progress restored; no callback errors.')
