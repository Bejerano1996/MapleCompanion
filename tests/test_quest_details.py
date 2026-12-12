import unittest
from types import SimpleNamespace
from unittest.mock import patch
from quest_details import readings,ocr_regions
import app
Q=dict(id='q',name='Natural Adhesive',need=[dict(name='Defeat Raffle',count=50,mobId=55),dict(name='Raffle Petal',count=25)])
DB=SimpleNamespace(monsters={})
def line(text,x=420,y=410):return dict(text=text,x=x,y=y,w=190,h=18)
REGION=(400,390,800,500)
class DetailReadingTests(unittest.TestCase):
    def test_counts_independent_of_cached_denominator(self):
        result=readings([line('Raffle 0 40'),line('Raffle Petal 58 / 25',y=440)],Q,DB,REGION)
        self.assertEqual(result,{0:dict(have=0,need=40),1:dict(have=58,need=25)})
    def test_ocr_zero_and_excess_items_allowed_but_excess_kills_rejected(self):
        self.assertEqual(readings([line('Raffle O 40')],Q,DB,REGION)[0]['have'],0)
        self.assertEqual(readings([line('Raffle 500 / 40')],Q,DB,REGION),{})
    def test_outside_summary_covered_and_other_objectives_rejected(self):
        self.assertEqual(readings([line('Raffle 0/40',x=50),line('Mesos 0/40')],Q,DB,REGION),{})
        self.assertEqual(readings([line('Raffle 0/40')],Q,DB,REGION,[(410,400,650,450)]),{})
    def test_conflicting_same_capture_and_missing_separator_are_not_guessed(self):
        self.assertEqual(readings([line('Raffle 0/40'),line('Raffle 0/50')],Q,DB,REGION),{})
        self.assertEqual(readings([line('Raffle 0040')],Q,DB,REGION),{})
    def test_detail_crop_is_bounded_deduplicated_and_requires_summary(self):
        self.assertEqual(ocr_regions([line('Chat: Raffle 0/40')],(800,600)),[])
        rows=[dict(line('Quest Summary'),h=22.5)]*2
        regions=ocr_regions(rows,(800,600));self.assertEqual(len(regions),1)
        self.assertTrue(0<=regions[0][0]<regions[0][2]<=800 and 0<=regions[0][1]<regions[0][3]<=600)
class ChainBindingTests(unittest.TestCase):
    def fixture(self):
        from test_quest_journal import journal_fixture
        from PIL import ImageDraw
        image,lines=journal_fixture()
        lines[4]['text']='Echoes of the Past'
        lines[5]['text']='o Echoes of the Past'
        lines += [line('Raffle 0 40',x=420,y=380),line('Raffle Petal 58 25',x=420,y=410),line('Natural Adhesive',x=420,y=600)]
        draw=ImageDraw.Draw(image)
        draw.rectangle((40,488,300,510),fill=(50,105,160))
        draw.rectangle((370,238,630,260),fill=(50,130,180))
        return image,lines
    def test_chain_header_and_step_counters_bind_without_changing_catalog(self):
        from quest_journal import read_journal
        image,lines=self.fixture();result=read_journal(image,lines,{'q':Q},db=DB)
        self.assertEqual(result['selected'],'q');self.assertEqual(result['chain_title'],'Echoes of the Past')
    def test_wrong_header_or_missing_counter_cannot_bind(self):
        from quest_journal import read_journal
        for kind in ('header','counters'):
            image,lines=self.fixture()
            if kind=='header':lines[5]['text']='Unrelated Chain'
            else:lines=[l for l in lines if l['text'] not in ('Raffle 0 40','Raffle Petal 58 25')]
            result=read_journal(image,lines,{'q':Q},db=DB)
            self.assertIsNone(result['selected'])
    def test_ambiguous_step_identity_is_not_guessed(self):
        from quest_journal import read_journal
        image,lines=self.fixture()
        self.assertIsNone(read_journal(image,lines,{'q':Q,'duplicate':dict(Q,id='duplicate')},db=DB)['selected'])

class DetailApplicationTests(unittest.TestCase):
    def subject(self):
        a=SimpleNamespace(db=SimpleNamespace(quests={'q':{**Q,'need':[dict(x) for x in Q['need']]}}),state=dict(active=['q'],progress={},done={},expanded=None),_reads={},focused=lambda:None)
        a._confirmed=lambda k,v,n=2:app.App._confirmed(a,k,v,n)
        a.done_steps=lambda q:set(a.state['done'].get(q,[]))
        a.restore_game_targets=lambda:app.App.restore_game_targets(a)
        return a
    def result(self):return dict(journal=dict(mode='in progress',selected='q',chain_title='Echoes of the Past'),detail_objectives={'q':{0:dict(have=0,need=40),1:dict(have=58,need=25)}})
    def test_requires_fresh_confirmation_preserves_canonical_name_and_copy(self):
        a=self.subject();original=a.db.quests['q']
        app.App.apply_detail_readings(a,self.result());self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
        app.App.apply_detail_readings(a,self.result());self.assertEqual(a.db.quests['q']['need'][0]['count'],40)
        self.assertEqual(original['need'][0]['count'],50);self.assertEqual(a.db.quests['q']['name'],'Natural Adhesive')
        self.assertEqual(a.state['quest_labels']['q'],'Echoes of the Past');self.assertEqual(a.state['expanded'],'q')
        self.assertNotIn(1,a.done_steps('q'))
        app.App.apply_detail_readings(a,self.result());self.assertIn(1,a.done_steps('q'))
    def test_delay_generation_and_interrupted_counter_break_confirmation(self):
        for mode in ('delay','generation','missing'):
            a=self.subject()
            with patch.object(app.time,'monotonic',return_value=100):app.App.apply_detail_readings(a,self.result())
            if mode=='generation':a._sync_generation=1
            if mode=='missing':
                empty=self.result();empty['detail_objectives']={};app.App.apply_detail_readings(a,empty)
            with patch.object(app.time,'monotonic',return_value=111 if mode=='delay' else 101):app.App.apply_detail_readings(a,self.result())
            self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
    def test_available_or_unaccepted_ids_cannot_override(self):
        for mode in ('available','completed'):
            a=self.subject();r=self.result();r['journal']['mode']=mode
            for _ in range(3):app.App.apply_detail_readings(a,r)
            self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
        a=self.subject();a.state['active']=[]
        for _ in range(3):app.App.apply_detail_readings(a,self.result())
        self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
    def test_renamed_observed_chain_does_not_complete_old_cached_prerequisite(self):
        a=self.subject();a.db.quests['q'].update(parent='Old Chain',requires='pre')
        a.db.quests['pre']=dict(id='pre',name='Old prerequisite',need=[])
        a.state.update(active=['q','pre'],tracked=[],completed=[],quest_labels={'q':'Echoes of the Past'})
        a._gone={};a._forget=lambda identity:a.state['active'].remove(identity)
        r=dict(quests=['q'],tracked=[],journal=dict(mode='in progress',visible=['q']),full=True,helper_visible=False)
        for _ in range(2):app.App._check_gone(a,r)
        self.assertEqual(a.state['completed'],[]);self.assertIn('pre',a.state['active'])
    def test_stale_reset_evidence_and_generation_cannot_be_replayed(self):
        for kind in ('old','generation'):
            a=self.subject();r=self.result();r['_detail_observed_at']=89 if kind=='old' else 99
            r['_detail_generation']=1 if kind=='generation' else 0
            with patch.object(app.time,'monotonic',return_value=100):
                for _ in range(3):app.App.apply_detail_readings(a,r)
            self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
    def test_restore_requires_matching_objective_identity_and_valid_count(self):
        a=self.subject();a.state['game_quest_targets']={'q':{'0':dict(name='Defeat Other',count=40),'1':dict(name='Raffle Petal',count=-1)}}
        a.restore_game_targets();self.assertEqual(a.db.quests['q']['need'][0]['count'],50)
        self.assertEqual(a.db.quests['q']['need'][1]['count'],25)
class ResetScopeTests(unittest.TestCase):
    def subject(self):
        import time
        a=SimpleNamespace(resetting=dict(seen=[],tracked=set(),window_seen=False,idle=0,started=time.time()),messages=[],finished=False)
        a._reset_message=lambda text:a.messages.append(text)
        a._finish_reset=lambda:setattr(a,'finished',True)
        return a
    def test_reset_available_and_completed_are_not_imported(self):
        for mode in ('available','completed'):
            a=self.subject()
            for _ in range(4):app.App._on_reset_read(a,dict(quests=['offer'],tracked=[],quest_window=True,journal=dict(mode=mode,visible=['offer'])))
            self.assertEqual(a.resetting['seen'],[]);self.assertFalse(a.finished)
    def test_reset_ignores_quest_titles_in_prose(self):
        a=self.subject()
        app.App._on_reset_read(a,dict(quests=['accepted','prose'],tracked=[],active_details=[],quest_window=True,journal=dict(mode='in progress',visible=['accepted'])))
        self.assertEqual(a.resetting['seen'],['accepted'])

if __name__=='__main__':unittest.main()
