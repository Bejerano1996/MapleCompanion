import unittest
from quest_chain_helper import chain_helper_matches
class ChainTests(unittest.TestCase):
 def test_guards(self):
  q={'10708':{'name':'The Florina Cook-Off','parent':'Florina Food Fight'}}
  line=lambda t,x,y:dict(text=t,x=x,y=y,w=150,h=15)
  lines=[line('Florina Food Fight',70,100),line('Quest Helper (3/5)',500,40),line('The Cook-Off',510,100)]
  journal=dict(mode='in progress',list_box=(20,50,330,400))
  self.assertEqual(chain_helper_matches(lines,journal,q),{'10708'})
  for mode in ('available','completed'):self.assertFalse(chain_helper_matches(lines,{**journal,'mode':mode},q))
  self.assertFalse(chain_helper_matches(lines[1:],journal,q))
  self.assertFalse(chain_helper_matches(lines,journal,{**q,'other':q['10708']}))
  self.assertFalse(chain_helper_matches(lines,journal,q,[(500,80,700,130)]))
if __name__=='__main__':unittest.main()
