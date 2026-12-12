"""Provider safety, image/geometry pairing and observation lifecycle; no network."""
import sys,tempfile,unittest,io,hashlib
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from metacw_source import MetaCW,PublicSourcePaused
from screen_quests import Tracker
class SourceTests(unittest.TestCase):
 def test_image_pair_atomic_and_corruption(self):
  with tempfile.TemporaryDirectory() as folder:
   c=MetaCW(folder);image=Image.new('RGB',(100,60),'green');stream=io.BytesIO();image.save(stream,format='PNG')
   descriptor=dict(detail={'id':'010003096','portals':[]},image_url='https://metacw.com/static/gd/map/10003096.webp',image_size=[100,60])
   c._write('map-010003096',descriptor)
   with patch.object(c,'_request',return_value=stream.getvalue()):path,detail=c.minimap('010003096')
   self.assertEqual(c.image_pair('010003096')[1],detail)
   Path(path).write_bytes(b'broken');self.assertIsNone(c.image_pair('010003096'))
 def test_wrong_size_never_commits_pair(self):
  with tempfile.TemporaryDirectory() as folder:
   c=MetaCW(folder);c._write('map-010003096',dict(detail={'id':'010003096'},image_url='https://metacw.com/static/gd/map/10003096.webp',image_size=[100,60]))
   stream=io.BytesIO();Image.new('RGB',(20,20)).save(stream,format='PNG')
   with patch.object(c,'_request',return_value=stream.getvalue()),self.assertRaises(ValueError):c.minimap('010003096')
   self.assertIsNone(c.image_pair('010003096'))
 def test_snapshot_previous_recovers(self):
  with tempfile.TemporaryDirectory() as folder:
   c=MetaCW(folder);c._write('test',{'good':1});c._write('test',{'good':2});(Path(folder)/'test.json').write_text('{}')
   self.assertEqual(c._read('test'),{'good':1})
 def test_unapproved_addresses_rejected_before_transport(self):
  with tempfile.TemporaryDirectory() as folder:
   c=MetaCW(folder)
   with patch('metacw_source.open_catalog_request') as request:
    for address in ('https://metacw.com/api/quests','https://metacw.com/search','https://example.com/db/quests','http://metacw.com/db/quests'):
     with self.assertRaises(ValueError):c._request(address)
    request.assert_not_called()
 def test_completed_not_imported_available_separate(self):
  tracker=Tracker();state={};row=dict(name='Unknown Quest',counts=[],selected=False,origin='journal',mode='completed')
  for i in range(3):tracker.feed([row],state,i)
  self.assertFalse(state['screen_quests'])
  row['mode']='available'
  for i in range(3,6):tracker.feed([row],state,i)
  self.assertEqual(next(iter(state['screen_quests'].values()))['status'],'available')
 def test_counts_require_fresh_proof_missing_never_completes(self):
  tracker=Tracker();state={};row=dict(name='Unknown Quest',counts=[dict(name='Item',have=10,need=10)],selected=True,origin='helper',mode='in progress')
  tracker.feed([row],state,0);self.assertFalse(state['screen_quests'])
  tracker.feed([row],state,1);record=next(iter(state['screen_quests'].values()));self.assertFalse(record['ready'])
  tracker.feed([row],state,2);self.assertTrue(next(iter(state['screen_quests'].values()))['ready'])
  for now in (3,4):tracker.feed([],state,now,journal={'mode':'in progress'})
  self.assertEqual(next(iter(state['screen_quests'].values()))['status'],'unconfirmed')
if __name__=='__main__':unittest.main()
