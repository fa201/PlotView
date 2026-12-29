import unittest
from types import SimpleNamespace
from unittest.mock import patch

import plotview as pv


class SessionTest(unittest.TestCase):
    def test_session_replaces_curve_ids(self):
        with patch.object(pv, 'app', pv.Application(), create=True) as app, \
                patch.object(pv.Curve, 'dic', {}), patch.object(pv.Curve, 'count', 0), \
                patch.object(pv.filedialog, 'askopenfilename') as choose:
            app.withdraw()
            self.addCleanup(app.destroy)
            choose.side_effect = ['session.pv', '', 'session.pv', 'fresh_session.pv']
            app.load_session()
            selectors = (app.active_curve_combo, app.active_curve_combo2)
            for selector in selectors:
                selector.set('4')
            app.selected_curve = '4'

            app.load_session()  # Cancel keeps the current selection.
            self.assertEqual(app.selected_curve, '4')
            self.assertEqual(len(pv.Curve.dic), 4)
            for selector in selectors:
                self.assertEqual(selector.get(), '4')

            pv.Curve.dic['5'] = object()  # Simulate a longer previous session.
            pv.Curve.count = 5
            app.load_session()
            self.assertEqual(list(pv.Curve.dic), ['1', '2', '3', '4'])
            self.assertIsNone(app.selected_curve)
            for selector in selectors:
                self.assertEqual(tuple(selector['values']), ('1', '2', '3', '4'))
                self.assertEqual(selector.get(), '')
                selector.set('1')
            app.active_curve(SimpleNamespace(widget=app.active_curve_combo))
            self.assertTrue(app.active_curve_name.get())

            app.load_session()
            self.assertEqual(pv.Curve.count, 0)
            self.assertFalse(pv.Curve.dic)
            self.assertIsNone(app.selected_curve)
            for selector in selectors:
                self.assertFalse(selector['values'])
                self.assertEqual(selector.get(), '')

            self.assertEqual(app.active_curve_name.get(), '')
            app.show_check_update()
            app.change_curve_color(SimpleNamespace(widget=app.curve_color_combo))
            app.change_curve_style(SimpleNamespace(widget=app.curve_style_combo))
