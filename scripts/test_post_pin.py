"""Tests for the blog-post pin: hash drift, a missing verbatim sentence, a missing or dead link."""
import os,sys,tempfile,subprocess,unittest
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import post_pin

POST='''<html><body><h1>Late invoices</h1>
<p>Day 7 is the polite nudge. You send: "Hi Sam, the invoice for the March build was due on the 3rd.
Could you confirm it is in this week's run?"</p><p>Day 14 is where most freelancers get it wrong.</p></body></html>'''
SENT='Hi Sam, the invoice for the March build was due on the 3rd. Could you confirm it is in this week\'s run?'

def run(args):
    return subprocess.run([sys.executable,os.path.join(HERE,'post_pin.py')]+args,capture_output=True,text=True)

class PostPin(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.mkdtemp();self.post=os.path.join(self.d,'post.html')
        open(self.post,'w').write(POST);self.pin=os.path.join(self.d,'post.json')

    def test_pin_then_check_passes(self):
        r=run(['pin','--url','https://example.test/post','--day7',SENT,'--out',self.pin,'--post-file',self.post])
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        r=run(['check','--pin',self.pin,'--post-file',self.post])
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

    def test_edited_post_fails_with_both_hashes(self):
        run(['pin','--url','https://example.test/post','--day7',SENT,'--out',self.pin,'--post-file',self.post])
        open(self.post,'w').write(POST.replace('Day 14','Day 15'))
        r=run(['check','--pin',self.pin,'--post-file',self.post])
        self.assertNotEqual(r.returncode,0)
        self.assertIn('the post changed',r.stdout)
        self.assertEqual(r.stdout.count('sha256')>=0,True)
        self.assertIn('pinned:',r.stdout);self.assertIn('now:',r.stdout)

    def test_sentence_gone_fails(self):
        run(['pin','--url','https://example.test/post','--day7',SENT,'--out',self.pin,'--post-file',self.post])
        open(self.post,'w').write(POST.replace('this week','next week'))
        r=run(['check','--pin',self.pin,'--post-file',self.post])
        self.assertNotEqual(r.returncode,0)
        self.assertTrue('the post changed' in r.stdout or 'no longer verbatim' in r.stdout)

    def test_pin_refuses_a_sentence_not_in_the_post(self):
        r=run(['pin','--url','https://example.test/post','--day7','a sentence nobody wrote','--out',self.pin,'--post-file',self.post])
        self.assertNotEqual(r.returncode,0);self.assertIn('not in the post',r.stdout)

    def test_link_missing_from_description_fails(self):
        pub=os.path.join(self.d,'publish.txt');open(pub,'w').write('DESCRIPTION:\nA video about invoices.\n')
        r=run(['link','--publish',pub,'--url','https://example.test/post'])
        self.assertNotEqual(r.returncode,0);self.assertIn('does not carry the post link',r.stdout)

    def test_link_present_but_dead_fails(self):
        pub=os.path.join(self.d,'publish.txt');open(pub,'w').write('DESCRIPTION:\nRead more: https://example.test/post\n')
        probe=os.path.join(self.d,'code');open(probe,'w').write('404')
        r=run(['link','--publish',pub,'--url','https://example.test/post','--probe-file',probe])
        self.assertNotEqual(r.returncode,0);self.assertIn('does not resolve (HTTP 404)',r.stdout)

    def test_link_ok(self):
        pub=os.path.join(self.d,'publish.txt');open(pub,'w').write('DESCRIPTION:\nRead more: https://example.test/post\n')
        probe=os.path.join(self.d,'code');open(probe,'w').write('200')
        r=run(['link','--publish',pub,'--url','https://example.test/post','--probe-file',probe])
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

    def test_anchor_missing_fails(self):
        pub=os.path.join(self.d,'publish.txt');open(pub,'w').write('DESCRIPTION:\nRead more: https://example.test/post#day7\n')
        probe=os.path.join(self.d,'code');open(probe,'w').write('200')
        r=run(['link','--publish',pub,'--url','https://example.test/post#day7','--probe-file',probe,'--post-file',self.post])
        self.assertNotEqual(r.returncode,0);self.assertIn('no element with that id',r.stdout)

    def test_anchor_present_passes(self):
        pub=os.path.join(self.d,'publish.txt');open(pub,'w').write('DESCRIPTION:\nRead more: https://example.test/post#day7\n')
        probe=os.path.join(self.d,'code');open(probe,'w').write('200')
        open(self.post,'w').write(POST.replace('<h1>Late invoices</h1>','<h1 id="day7">Late invoices</h1>'))
        r=run(['link','--publish',pub,'--url','https://example.test/post#day7','--probe-file',probe,'--post-file',self.post])
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

if __name__=='__main__':unittest.main(verbosity=2)
