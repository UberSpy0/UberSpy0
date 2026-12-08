"""Run with python3 -m unittest discover -s scripts."""
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import charts
import live


class Charts(unittest.TestCase):
    def test_numeric_only(self):
        for expr in ['__import__("os")', 'v.real', '2**9999', '[t]', '1/0', 'sqrt(-1)']:
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                charts.formula(expr)({'t':0,'v':1})
        self.assertAlmostEqual(charts.formula('0.5 + 0.4*sin(t*pi)')({'t':.5,'pi':3.141592653589793}),.9)

    def test_indicators(self):
        days = [(None,n,0) for n in (2,1,0,3,4,8)]
        for metric, expected in [('sum',18),('days',5),('record',8),('streak',3)]:
            self.assertEqual(charts.series(days,metric)[1],expected)

    @patch('charts.font_face',return_value='')
    def test_every_view_and_zero_activity(self,_font):
        data = live.load()
        for week in data['year']['contributionCalendar']['weeks']:
            for day in week['contributionDays']:
                day['contributionCount'] = 0
        for view in ('line','grid','ring','bars','custom'):
            for small in (True,False):
                with self.subTest(view=view, small=small):
                    spec = dict(view=view,days=28,title='A & B',metric='sum',color='cyan')
                    alt,svg = charts.chart(data,spec,small)
                    self.assertIn('A & B — 0',alt)
                    self.assertIn('prefers-reduced-motion',svg)
                    self.assertEqual(ET.fromstring(svg).attrib['aria-label'],alt)

    @patch('charts.font_face',return_value='')
    def test_disabled_effects(self,_font):
        with patch.dict(charts.EFFECTS,neon=False,glow=False,live_dot=False):
            spec=dict(view='grid',days=365,title='Days',metric='days',color='cyan')
            _,svg=charts.chart(live.load(),spec)
            for key in ('class="neon"', 'class="live"', 'filter="url(#glow)"'):
                self.assertNotIn(key,svg)
