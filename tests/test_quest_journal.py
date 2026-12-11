import unittest
from types import SimpleNamespace
from unittest.mock import patch
from PIL import Image,ImageDraw
import app
from quest_journal import read_journal,unique_title

def line(text,x,y,w=100,h=14):return dict(text=text,x=x,y=y,w=w,h=h)
QUESTS={'old':dict(id='old',name='Embers in the Garden'),'arwen':dict(id='arwen',name='Arwen and the Glass Shoe')}
def journal_fixture(mode='in progress',missing_tabs=False):
    image=Image.new('RGB',(800,760),'gray');draw=ImageDraw.Draw(image)
    i=('available','in progress','completed').index(mode)
    draw.rectangle((i*100+3,210,i*100+97,235),fill=(210,65,90))
    lines=[line('QUEST',4,185),line('Available',20,217,60)]
    if not missing_tabs:lines += [line('In Progress',120,217,60),line('Completed',220,217,60)]
    lines += [line('Arwen and the Glass Shoe',50,490,245),line('Arwen and the Glass S...',380,240,190),line('Quest Summary',360,345,150),line('DETAILS',245,710,70),line('FORFEIT',680,710,60)]
    return image,lines
class JournalTests(unittest.TestCase):
    def test_selected_red_tab_distinguishes_acceptance_from_offer(self):
        for mode in ('available','in progress','completed'):
            image,lines=journal_fixture(mode)
            result=read_journal(image,lines,QUESTS)
            self.assertEqual(result['mode'],mode)
            self.assertEqual(result['visible'],['arwen'])
            self.assertEqual(result['selected'],'arwen' if mode=='in progress' else None)
    def test_white_text_tabs_missing_from_ocr_recover_from_anchored_red_geometry(self):
        for mode in ('available','in progress','completed'):
            image,lines=journal_fixture(mode,True)
            self.assertEqual(read_journal(image,lines,QUESTS)['mode'],mode)
    def test_follow_up_crop_retains_header_for_omitted_tab_recovery(self):
        image,lines=journal_fixture(missing_tabs=True)
        first=read_journal(image,lines,QUESTS);left,top,right,bottom=first['window_box']
        cropped=[line for line in lines if left<=line['x']<=right and top<=line['y']<=bottom]
        second=read_journal(image,cropped,QUESTS)
        self.assertEqual(second['mode'],'in progress');self.assertEqual(second['visible'],['arwen'])
    def test_recorded_crop_tab_and_footer_ocr_errors_are_anchored(self):
        image,lines=journal_fixture(missing_tabs=True)
        lines[1].update(text='vailabl',x=29,w=44)
        lines=[l for l in lines if l['text']!='DETAILS']
        lines[-1]['text']='FORFEIT e'
        result=read_journal(image,lines,QUESTS)
        self.assertEqual(result['mode'],'in progress');self.assertEqual(result['selected'],'arwen')
    def test_no_selected_color_cannot_guess_tab(self):
        image,lines=journal_fixture();image.paste('gray',(0,210,330,236))
        self.assertIsNone(read_journal(image,lines,QUESTS))
    def test_no_footer_or_missing_frame_cannot_recover_omitted_tabs(self):
        image,lines=journal_fixture(missing_tabs=True)
        self.assertIsNone(read_journal(image,[x for x in lines if x['text']!='QUEST'],QUESTS))
        self.assertIsNone(read_journal(image,[x for x in lines if x['text'] not in ('DETAILS','FORFEIT')],QUESTS))
    def test_partial_occlusion_blocks_journal_reconciliation(self):
        image,lines=journal_fixture()
        self.assertIsNone(read_journal(image,lines,QUESTS,[(20,300,100,400)]))
        self.assertIsNotNone(read_journal(image,lines,QUESTS,[(780,0,800,760)]))
    def test_similar_numbered_truncated_titles_not_guessed(self):
        rows={'a':dict(name='A Long Quest Chapter 1'),'b':dict(name='A Long Quest Chapter 2')}
        self.assertIsNone(unique_title('A Long Quest Chapter...',rows))
        self.assertEqual(unique_title('A Long Quest Chapter 2',rows),'b')
class ReconcileTests(unittest.TestCase):
    def subject(self):
        state=dict(active=['old','arwen'],tracked=[],completed=[],done={'old':[0]},progress={'old':{'0':17}},unseen_quests=[])
        a=SimpleNamespace(state=state,_reads={},_drop_gone_quest_routes=lambda:None)
        a._confirmed=lambda key,value,needed=2:app.App._confirmed(a,key,value,needed)
        return a
    def result(self,mode='in progress',**kwargs):return dict(full=True,tracked=[],active_details=[],journal=dict(mode=mode,visible=['arwen']),**kwargs)
    def test_stale_saved_card_parked_after_two_reads_without_claiming_completion(self):
        a=self.subject()
        self.assertFalse(app.App.reconcile_journal(a,self.result()))
        self.assertTrue(app.App.reconcile_journal(a,self.result()))
        self.assertEqual(a.state['active'],['arwen']);self.assertEqual(a.state['completed'],[])
        self.assertEqual(a.state['progress']['old'],{'0':17});self.assertIn('old',a.state['unseen_quests'])
    def test_helper_positive_keeps_quest_off_screen_in_scrolled_journal(self):
        a=self.subject();r=self.result();r['tracked']=['old']
        for _ in range(2):app.App.reconcile_journal(a,r)
        self.assertIn('old',a.state['active'])
    def test_interrupted_expired_or_partial_scan_cannot_park(self):
        a=self.subject()
        with patch.object(app.time,'monotonic',return_value=100):app.App.reconcile_journal(a,self.result())
        with patch.object(app.time,'monotonic',return_value=111):self.assertFalse(app.App.reconcile_journal(a,self.result()))
        app.App.reconcile_journal(a,dict(full=False,journal=None))
        self.assertFalse(app.App.reconcile_journal(a,self.result()))
        self.assertIn('old',a.state['active'])
    def test_switching_tabs_breaks_consecutive_confirmation(self):
        a=self.subject();app.App.reconcile_journal(a,self.result())
        app.App.reconcile_journal(a,self.result('available'))
        self.assertFalse(app.App.reconcile_journal(a,self.result()))
        self.assertIn('old',a.state['active'])
    def test_complete_journal_crop_can_confirm_without_whole_game_scan(self):
        a=self.subject();r=self.result();r['full']=False;r['journal']['complete_frame']=True
        for _ in range(2):app.App.reconcile_journal(a,r)
        self.assertNotIn('old',a.state['active'])
    def test_available_offers_stay_suggestions_and_open_section(self):
        a=self.subject();a.state['active']=['old']
        for _ in range(2):app.App.reconcile_journal(a,self.result('available'))
        self.assertEqual(a.state['active'],['old']);self.assertEqual(a.state['observed_available_quests'],['arwen'])
        self.assertTrue(a.state['suggest_open'])
    def test_available_offer_removes_incorrect_saved_active_copy_without_erasing_progress(self):
        a=self.subject()
        for _ in range(2):app.App.reconcile_journal(a,self.result('available'))
        self.assertNotIn('arwen',a.state['active']);self.assertIn('arwen',a.state['unseen_quests'])
        self.assertEqual(a.state['completed'],[])
    def test_observed_available_prioritized_even_without_route_or_cached_prerequisites(self):
        rows={key:dict(value,levelMin=1,exp=100,npc=None) for key,value in QUESTS.items()}
        a=SimpleNamespace(state=dict(level=40,active=[],completed=[],observed_available_quests=['arwen']),db=SimpleNamespace(quests=rows),
            distances=lambda:{},available=lambda q:False,quest_value=lambda q:None,fetch_rank_guide=lambda q:None)
        with patch.object(app,'npc_map',return_value=None):picks=app.App.suggested_quests(a)
        self.assertEqual([x[0]['id'] for x in picks],['arwen'])
if __name__=='__main__':unittest.main()
