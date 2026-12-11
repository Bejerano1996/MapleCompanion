from types import SimpleNamespace
import unittest
import app
from quest_travel import map_mentions,travel_entries

class QuestTravelTests(unittest.TestCase):
    def maps(self):return {'010002071':{'displayName':'The Tree Tunnel At the Forest Up North'},
                          '010005054':{'displayName':'Sleepy Dungeon V'},
                          '010006000':{'displayName':'Forgotten Hollow'},
                          'wrong':{'displayName':'Sleepy Dungeon VI'}}
    def test_wrapped_summary_maps_use_exact_names_and_roman_numbers(self):
        text='Descend into Forgotten Hollow. The Tree Tunnel At the Forest Up North, or Sleepy Dungeon V.'
        self.assertEqual(map_mentions(text,self.maps()),['010006000','010002071','010005054'])
        self.assertNotIn('wrong',map_mentions(text,self.maps()))
    def test_hollow_uses_nearest_reachable_known_entrance(self):
        subject=SimpleNamespace(db=SimpleNamespace(maps=self.maps()),distances=lambda:{'010002071':9,'010005054':2})
        self.assertEqual(app.App.quest_goal(subject,'10611')[0],'010005054')
    def test_travel_has_directions_not_invented_portal_coordinates(self):
        entries=travel_entries('10611',self.maps())
        self.assertEqual(len(entries),2);self.assertIn('bottom right',entries[1][1])
        self.assertEqual(travel_entries('other',self.maps()),[])
    def test_travel_stage_is_not_prematurely_shown_as_turn_in(self):
        subject=SimpleNamespace(state=dict(active=['10611'],expanded='10611',progress={}),
            db=SimpleNamespace(quests={'10611':{'name':'Welcome to the Hollow','need':[]}},maps=self.maps()),
            guides={}, focused=lambda:None,done_steps=lambda identity:set(),
            quest_goal=lambda identity:('010002071',None,'Entrance'))
        text,_,finished=app.App.next_objective(subject)
        self.assertIn('Tree Tunnel',text);self.assertFalse(finished)
    def test_no_missing_map_id_is_fabricated(self):
        self.assertEqual(travel_entries('10611',{}),[])
    def test_chain_cycles_and_or_prerequisites_are_not_invented(self):
        from quest_lifecycle import required_ancestors
        rows={'a':{'requires':'b'},'b':{'requires':'a'},'c':{'requiresAny':['a']}}
        self.assertEqual(required_ancestors({'a'},rows),{'b'})
        self.assertEqual(required_ancestors({'c'},rows),set())

if __name__=='__main__':unittest.main()
