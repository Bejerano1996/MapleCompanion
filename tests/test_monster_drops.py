import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from metacw_source import MetaCW,parse_mob_drops
class DropsTests(unittest.TestCase):
 def page(self,body):return '<link rel="canonical" href="https://metacw.com/db/mob/44"><h1>Clang</h1><div id="drops">'+body+'</div>'
 def test_records_keep_identity_and_type(self):
  p=self.page('<table><tr><td></td><td><a href="/db/item/4000040">Clang Claw</a></td><td>Etc</td><td>63 mesos</td></tr></table>')
  value=parse_mob_drops(p,44);self.assertEqual(value['items'][0]['name'],'Clang Claw');self.assertNotIn('rate',value['items'][0]);self.assertIn('unknown',value['notice'])
  with tempfile.TemporaryDirectory() as folder:
   c=MetaCW(folder)
   with patch.object(c,'_request',return_value=p) as request:
    self.assertEqual(c.mob_drops(44),c.mob_drops(44));self.assertEqual(request.call_count,1)
 def test_missing_table_not_empty_success(self):
  with self.assertRaises(ValueError):parse_mob_drops(self.page('Changed markup'),44)
  with self.assertRaises(ValueError):parse_mob_drops(self.page('Drops (0)'),45)
 def test_explicit_empty(self):self.assertEqual(parse_mob_drops(self.page('Drops (0)'),44)['items'],[])
if __name__=='__main__':unittest.main()
