"""The two things the 10 Dec failure had to start saying out loud.

A scene that runs out of draw budget is not a scene whose drawings were rejected, and one slow
provider may not eat a third of what the scene has left.
"""
import os,sys,unittest
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import paint

BUDGET='redraw 2 failed: draw capacity: per-scene draw budget 600s used up after 4 attempt(s): gemini:gemini-3.5-flash: AllFailed(every provider cooling)'
QUALITY='defects remain after 2 redraws: stray diagonal line; large empty space in the lower half'

class FailureClass(unittest.TestCase):
    def test_budget_only(self):
        head,kind,_=paint.classify_failures([(1,[BUDGET]),(5,[BUDGET])])
        self.assertEqual(kind,'budget');self.assertIn('draw budget exhausted',head)

    def test_quality_only(self):
        head,kind,_=paint.classify_failures([(0,[QUALITY]),(5,[QUALITY])])
        self.assertEqual(kind,'quality');self.assertIn('quality gate failed',head)

    def test_mixed_is_named_as_both(self):
        head,kind,classes=paint.classify_failures([(0,[QUALITY]),(1,[BUDGET])])
        self.assertEqual(kind,'mixed');self.assertIn('ran out of draw budget',head)
        self.assertEqual(dict(classes)[1],'budget');self.assertEqual(dict(classes)[0],'quality')

    def test_one_attempt_cannot_eat_a_third_of_the_scene(self):
        self.assertEqual(paint.attempt_timeout(600,120),120)      # plenty left: the normal cap
        self.assertEqual(paint.attempt_timeout(180,120),60)       # a third of what is left
        self.assertEqual(paint.attempt_timeout(30,120),20)        # never below the floor
        self.assertLessEqual(paint.attempt_timeout(600,120),600/3.0*3)  # sanity

if __name__=='__main__':unittest.main(verbosity=2)
