import unittest
from simulate import Case,make_cases,model,summarize,percentile
class Tests(unittest.TestCase):
    def test_matched_comparison(self):
        cases=make_cases()
        a=[model(c,'AS_IS') for c in cases];b=[model(c,'TO_BE') for c in cases]
        self.assertEqual([r['order_id'] for r in a],[r['order_id'] for r in b])
        self.assertEqual(summarize(a)['stockout_pct'],summarize(b)['stockout_pct'])
        self.assertLess(summarize(b)['mean_cycle_minutes'],summarize(a)['mean_cycle_minutes'])
    def test_stock_wait_preserved(self):
        c=Case('X',False,True,5,4,30,400)
        a=model(c,'AS_IS');b=model(c,'TO_BE')
        self.assertEqual(a['stock_wait_minutes'],b['stock_wait_minutes'])
        self.assertGreater(b['cycle_minutes'],400)
    def test_sensitivity_monotonic(self):
        c=Case('X',True,False,5,4,30,400)
        self.assertGreater(model(c,'TO_BE',0)['cycle_minutes'],model(c,'TO_BE',.9)['cycle_minutes'])
        self.assertRaises(ValueError,model,c,'TO_BE',1.1)
    def test_quantile(self):
        self.assertEqual(percentile([0,10],.9),9)
if __name__=='__main__':unittest.main()
