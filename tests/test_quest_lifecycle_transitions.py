from types import SimpleNamespace
import unittest
from unittest.mock import patch
import app
import sync

class QuestLifecycleTests(unittest.TestCase):
    def subject(self,needs=1,done=True,chain=False):
        quests={'old':{'id':'old','name':'Old Quest','need':[{'count':1}]*needs},
                'new':{'id':'new','name':'New Quest','need':[{'count':1}], 'requires':'old' if chain else None}}
        state=dict(active=['old','new'],tracked=['old','new'],completed=[],done={'old':list(range(needs)) if done else []},progress={'old':{'0':0}},unseen_quests=[])
        a=SimpleNamespace(state=state,db=SimpleNamespace(quests=quests),_gone={},focus=[(0,0,100,100)])
        a.done_steps=lambda identity:set(state['done'].get(identity,[]))
        def forget(identity):
            for key in ('active','tracked','unseen_quests'):
                if identity in state[key]:state[key].remove(identity)
            state['done'].pop(identity,None);state['progress'].pop(identity,None)
        a._forget=forget
        return a
    def read(self,**kwargs):return dict(quests=['new'],tracked=['new'],full=True,helper_visible=True,**kwargs)
    def test_last_finished_regular_quest_is_removed_with_empty_visible_helper(self):
        a=self.subject();a.state['active']=['old'];a.state['tracked']=['old']
        for _ in range(app.GONE_AFTER):app.App._check_gone(a,dict(quests=[],tracked=[],full=True,helper_visible=True))
        self.assertNotIn('old',a.state['active']);self.assertIn('old',a.state['completed'])
    def test_missing_incomplete_quest_is_parked_without_losing_progress(self):
        a=self.subject(done=False)
        for _ in range(app.GONE_AFTER):app.App._check_gone(a,self.read())
        self.assertNotIn('old',a.state['active']);self.assertIn('old',a.state['unseen_quests'])
        self.assertEqual(a.state['progress']['old'],{'0':0});self.assertNotIn('old',a.state['completed'])
    def test_zero_objective_chain_predecessor_retires_after_successor_confirmed(self):
        a=self.subject(needs=0,chain=True)
        with patch.object(app.time,'monotonic',return_value=100):
            app.App._check_gone(a,self.read());self.assertNotIn('old',a.state['completed'])
            app.App._check_gone(a,self.read())
        self.assertIn('old',a.state['completed']);self.assertNotIn('old',a.state['active'])
    def test_unknown_or_unaccepted_chain_title_does_not_complete_predecessor(self):
        a=self.subject(needs=0,chain=True);a.state['active']=['old'];a.state['tracked']=['old']
        for _ in range(6):app.App._check_gone(a,dict(quests=['new'],tracked=[],full=True,helper_visible=False))
        self.assertEqual(a.state['completed'],[]);self.assertIn('old',a.state['active'])
    def test_hidden_helper_and_covered_reads_do_not_remove_quests(self):
        for result in (dict(quests=[],tracked=[],full=True,helper_visible=False),self.read(quest_obscured=True)):
            a=self.subject()
            for _ in range(9):app.App._check_gone(a,result)
            self.assertIn('old',a.state['active']);self.assertEqual(a.state['completed'],[])
    def test_chain_confirmation_expires_and_generation_changes_reset_it(self):
        a=self.subject(needs=0,chain=True)
        for now,generation in [(100,0),(111,0),(112,1)]:
            a._sync_generation=generation
            with patch.object(app.time,'monotonic',return_value=now):app.App._check_gone(a,self.read())
            self.assertEqual(a.state['completed'],[])
    def test_partial_scan_does_not_complete_chain(self):
        a=self.subject(needs=0,chain=True)
        for _ in range(3):app.App._check_gone(a,dict(quests=['new'],tracked=['new'],full=False,helper_visible=True))
        self.assertEqual(a.state['completed'],[])
    def test_active_detail_can_prove_chain_without_helper_counts(self):
        a=self.subject(needs=0,chain=True)
        for _ in range(2):app.App._check_gone(a,dict(quests=['new'],tracked=[],active_details=['new'],full=True,helper_visible=False))
        self.assertIn('old',a.state['completed'])

def line(text,x,y,w=300):return dict(text=text,x=x,y=y,w=w,h=18)

class SummaryTests(unittest.TestCase):
    def setUp(self):self.quests={'q':dict(id='q',name='Welcome to the Hollow')}
    def lines(self):return [line('Quest Summary',30,170),line('Descend into Forgotten Hollow and look for',30,210),line('surviving fairies.',30,235),line('Welcome to the Hollow',30,290),line('FORFEIT',350,540,65)]
    def test_zero_objective_active_detail_is_recognized(self):
        accepted,texts=sync.active_summary(self.lines(),{'q':1},self.quests)
        self.assertEqual(accepted,{'q'});self.assertIn('Forgotten Hollow',texts['q'])
    def test_recorded_ocr_welcotne_is_unique_but_truncated_title_is_not_proof(self):
        lines=self.lines();lines[0]['text']='Quest\u2022Summary';lines[3]['text']='Welcotne to the Hollow'
        self.assertEqual(sync.active_summary(lines,{'q':.95},self.quests)[0],{'q'})
        lines[3]['text']='Welcome to the...'
        self.assertEqual(sync.active_summary(lines,{'q':1},self.quests)[0],set())
    def test_ambiguous_similar_titles_are_not_guessed(self):
        rows={**self.quests,'other':dict(id='other',name='Welcome to the Hollows')}
        lines=self.lines();lines[3]['text']='Welcotne to the Hollow'
        self.assertEqual(sync.active_summary(lines,{'q':.95,'other':.94},rows)[0],set())
    def test_available_offer_without_forfeit_is_not_acceptance(self):
        self.assertEqual(sync.active_summary(self.lines()[:-1],{'q':1},self.quests)[0],set())
    def test_other_windows_forfeit_button_does_not_prove_acceptance(self):
        lines=self.lines();lines[-1]['x']=1500
        self.assertEqual(sync.active_summary(lines,{'q':1},self.quests)[0],set())
    def test_helper_header_supports_zero_count_quests(self):
        lines=[line('Quest Helper (1/5)',900,40),line('Welcome to the Hollow',900,80)]
        self.assertEqual(sync.tracked_quests(lines,{'q':1},self.quests),{'q'})
        self.assertTrue(sync.helper_header_visible([line('Quest Helper (0/5)',900,40)]))

if __name__=='__main__':unittest.main()
