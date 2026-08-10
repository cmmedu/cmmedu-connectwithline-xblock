# -*- coding: utf-8 -*-
"""
Tests unitarios para el XBlock connectwithline.
"""
import json
import unittest

from mock import Mock

from opaque_keys.edx.locations import SlashSeparatedCourseKey
from xblock.field_data import DictFieldData

from .connectwithline import ConnectionsGroupsList, ConnectWithLineXBlock


class TestRequest(object):
    """Objeto tipo request para invocar @XBlock.json_handler como en LMS."""

    method = None
    body = None
    success = None


class TestNormalizeColor(unittest.TestCase):
    """normalize_color es estático: no necesita instancia ni runtime."""

    X = ConnectWithLineXBlock

    def test_valid_short_hex(self):
        self.assertEqual(self.X.normalize_color('#fff', '#000000'), '#fff')

    def test_valid_long_hex(self):
        self.assertEqual(self.X.normalize_color('#aabbcc', '#000000'), '#aabbcc')

    def test_invalid_falls_back_to_default(self):
        self.assertEqual(self.X.normalize_color('red', '#000000'), '#000000')
        self.assertEqual(self.X.normalize_color('#gggggg', '#000000'), '#000000')
        self.assertEqual(self.X.normalize_color('#12345', '#000000'), '#000000')

    def test_none_falls_back_to_default(self):
        self.assertEqual(self.X.normalize_color(None, '#000000'), '#000000')

    def test_strips_whitespace(self):
        self.assertEqual(self.X.normalize_color('  #fff  ', '#000000'), '#fff')


class TestConnectionsGroupsList(unittest.TestCase):
    """
    Field custom que migra el valor legado (un solo dict) a una lista de un
    elemento, para no romper instancias antiguas del bloque.
    """

    def setUp(self):
        self.field = ConnectionsGroupsList()

    def test_upgrades_single_dict_to_list(self):
        self.assertEqual(
            self.field.from_json({'0': 1, '1': 0}),
            [{'0': 1, '1': 0}],
        )

    def test_passes_through_list(self):
        value = [{'0': 1}, {'0': 2}]
        self.assertEqual(self.field.from_json(value), value)

    def test_passes_through_none(self):
        self.assertIsNone(self.field.from_json(None))

    def test_rejects_other_types(self):
        with self.assertRaises(TypeError):
            self.field.from_json('not-a-list-or-dict')


class TestConnectWithLineLogicStatic(unittest.TestCase):
    """
    Pruebas de la lógica de calificación (_get_correct_connections_groups,
    _is_correct, _evaluate_connections) usando una instancia con runtime
    simulado, sin pasar por handlers HTTP.
    """

    @classmethod
    def make_an_xblock(cls, **kw):
        course_id = SlashSeparatedCourseKey('foo', 'bar', 'baz')
        runtime = Mock(
            course_id=course_id,
            service=Mock(return_value=Mock(_catalog={})),
            publish=Mock(),
        )
        scope_ids = Mock()
        field_data = DictFieldData(kw)
        xblock = ConnectWithLineXBlock(runtime, field_data, scope_ids)
        xblock.xmodule_runtime = runtime
        return xblock

    def setUp(self):
        self.xblock = self.make_an_xblock()

    def test_get_correct_connections_groups_normalizes_keys_and_values(self):
        self.xblock.correct_connections = [{0: '1', '2': 3}]
        self.assertEqual(
            self.xblock._get_correct_connections_groups(),
            [{'0': 1, '2': 3}],
        )

    def test_get_correct_connections_groups_skips_invalid_entries(self):
        self.xblock.correct_connections = [
            {'0': 'no-es-numero', '1': 2},
            'no-es-dict',
            {'0': 3},
        ]
        self.assertEqual(
            self.xblock._get_correct_connections_groups(),
            [{'1': 2}, {'0': 3}],
        )

    def test_is_correct_exact_match(self):
        self.xblock.correct_connections = [{'0': 0, '1': 1}]
        self.assertTrue(self.xblock._is_correct({'0': 0, '1': 1}))

    def test_is_correct_no_match(self):
        self.xblock.correct_connections = [{'0': 0, '1': 1}]
        self.assertFalse(self.xblock._is_correct({'0': 1, '1': 0}))

    def test_is_correct_matches_any_of_multiple_groups(self):
        self.xblock.correct_connections = [
            {'0': 0, '1': 1},
            {'0': 1, '1': 0},
        ]
        self.assertTrue(self.xblock._is_correct({'0': 1, '1': 0}))

    def test_evaluate_connections_no_groups_marks_all_false(self):
        self.xblock.correct_connections = []
        result = self.xblock._evaluate_connections({'0': 1, '1': 2})
        self.assertEqual(result, {'0': False, '1': False})

    def test_evaluate_connections_exact_match(self):
        self.xblock.correct_connections = [{'0': 0, '1': 1}]
        result = self.xblock._evaluate_connections({'0': 0, '1': 1})
        self.assertEqual(result, {'0': True, '1': True})

    def test_evaluate_connections_picks_closest_group(self):
        self.xblock.correct_connections = [
            {'0': 0, '1': 1},  # 0 aciertos contra la respuesta de abajo
            {'0': 5, '1': 1},  # 1 acierto ('1' coincide)
        ]
        result = self.xblock._evaluate_connections({'0': 9, '1': 1})
        self.assertEqual(result, {'0': False, '1': True})

    def test_max_score_with_has_score_true(self):
        self.xblock.weight = 7
        self.assertEqual(self.xblock.max_score(), 7)

    def test_max_score_with_has_score_false(self):
        self.xblock.has_score = False
        self.assertIsNone(self.xblock.max_score())


class TestConnectWithLineHandlers(unittest.TestCase):
    """Pruebas de los @XBlock.json_handler expuestos por el bloque."""

    @classmethod
    def make_an_xblock(cls, **kw):
        course_id = SlashSeparatedCourseKey('foo', 'bar', 'baz')
        runtime = Mock(
            course_id=course_id,
            service=Mock(return_value=Mock(_catalog={})),
            publish=Mock(),
        )
        scope_ids = Mock()
        field_data = DictFieldData(kw)
        xblock = ConnectWithLineXBlock(runtime, field_data, scope_ids)
        xblock.xmodule_runtime = runtime
        return xblock

    def setUp(self):
        self.xblock = self.make_an_xblock(
            correct_connections=[{'0': 0, '1': 1, '2': 2, '3': 3}],
        )

    @staticmethod
    def _request(payload):
        request = TestRequest()
        request.method = 'POST'
        request.body = json.dumps(payload).encode('utf-8')
        return request

    # -- submit_answer ---------------------------------------------------

    def test_submit_answer_correct(self):
        response = self.xblock.submit_answer(self._request({
            'connections': {'0': 0, '1': 1, '2': 2, '3': 3},
        }))
        body = response.json_body
        self.assertEqual(body['result'], 'success')
        self.assertTrue(body['is_correct'])
        self.assertEqual(body['score'], 1.0)
        self.assertEqual(body['attempts'], 1)
        self.assertEqual(self.xblock.attempts, 1)
        self.assertEqual(self.xblock.score, 1.0)
        self.assertEqual(self.xblock.user_connections, {'0': 0, '1': 1, '2': 2, '3': 3})

    def test_submit_answer_incorrect(self):
        response = self.xblock.submit_answer(self._request({
            'connections': {'0': 1, '1': 0, '2': 2, '3': 3},
        }))
        body = response.json_body
        self.assertEqual(body['result'], 'success')
        self.assertFalse(body['is_correct'])
        self.assertEqual(body['score'], 0.0)
        self.assertEqual(self.xblock.score, 0.0)

    def test_submit_answer_publishes_weighted_grade(self):
        self.xblock.weight = 4
        self.xblock.submit_answer(self._request({
            'connections': {'0': 0, '1': 1, '2': 2, '3': 3},
        }))
        self.xblock.runtime.publish.assert_called_once_with(
            self.xblock,
            'grade',
            {'value': 4.0, 'max_value': 4},
        )

    def test_submit_answer_blocked_when_no_attempts_left(self):
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        response = self.xblock.submit_answer(self._request({
            'connections': {'0': 0, '1': 1, '2': 2, '3': 3},
        }))
        body = response.json_body
        self.assertEqual(body['result'], 'error')
        self.assertEqual(self.xblock.attempts, 1)
        self.xblock.runtime.publish.assert_not_called()

    def test_submit_answer_unlimited_attempts_never_blocks(self):
        self.xblock.max_attempts = 0
        self.xblock.attempts = 50
        response = self.xblock.submit_answer(self._request({
            'connections': {'0': 0, '1': 1, '2': 2, '3': 3},
        }))
        self.assertEqual(response.json_body['result'], 'success')
        self.assertEqual(self.xblock.attempts, 51)

    def test_submit_answer_rejects_non_dict_connections(self):
        response = self.xblock.submit_answer(self._request({'connections': ['0', '1']}))
        body = response.json_body
        self.assertEqual(body['result'], 'error')
        self.assertEqual(self.xblock.attempts, 0)

    def test_submit_answer_rejects_non_castable_values(self):
        response = self.xblock.submit_answer(self._request({
            'connections': {'0': 'no-es-numero'},
        }))
        body = response.json_body
        self.assertEqual(body['result'], 'error')
        self.assertEqual(self.xblock.attempts, 0)

    def test_submit_answer_normalizes_connection_types(self):
        response = self.xblock.submit_answer(self._request({
            'connections': {0: '1'},
        }))
        self.assertEqual(response.json_body['connections'], {'0': 1})

    # -- get_state ---------------------------------------------------------

    def test_get_state_before_answering(self):
        self.xblock.max_attempts = 2
        response = self.xblock.get_state(self._request({}))
        body = response.json_body
        self.assertEqual(body['result'], 'success')
        self.assertFalse(body['no_mas_intentos'])
        self.assertEqual(body['connection_results'], {})
        self.assertEqual(body['texto_intentos'], 'Ha realizado 0 de 2 intentos')

    def test_get_state_singular_intento_text(self):
        self.xblock.max_attempts = 1
        response = self.xblock.get_state(self._request({}))
        self.assertEqual(response.json_body['texto_intentos'], 'Ha realizado 0 de 1 intento')

    def test_get_state_no_mas_intentos_true_when_exhausted(self):
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        self.xblock.score = 0.0
        response = self.xblock.get_state(self._request({}))
        self.assertTrue(response.json_body['no_mas_intentos'])

    def test_get_state_unlimited_attempts_never_exhausted(self):
        self.xblock.max_attempts = 0
        self.xblock.attempts = 100
        response = self.xblock.get_state(self._request({}))
        self.assertFalse(response.json_body['no_mas_intentos'])
        self.assertEqual(response.json_body['texto_intentos'], '')

    def test_get_state_includes_connection_results_after_attempt(self):
        self.xblock.attempts = 1
        self.xblock.user_connections = {'0': 0, '1': 1, '2': 2, '3': 3}
        response = self.xblock.get_state(self._request({}))
        self.assertEqual(
            response.json_body['connection_results'],
            {'0': True, '1': True, '2': True, '3': True},
        )

    def test_get_state_can_show_answer_true_when_exhausted_and_incorrect(self):
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        self.xblock.score = 0.0
        response = self.xblock.get_state(self._request({}))
        self.assertTrue(response.json_body['can_show_answer'])

    def test_get_state_can_show_answer_false_when_correct(self):
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        self.xblock.score = 1.0
        response = self.xblock.get_state(self._request({}))
        self.assertFalse(response.json_body['can_show_answer'])

    def test_get_state_can_show_answer_false_when_setting_is_never(self):
        self.xblock.show_answer = 'never'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        self.xblock.score = 0.0
        response = self.xblock.get_state(self._request({}))
        self.assertFalse(response.json_body['can_show_answer'])

    # -- get_correct_answer --------------------------------------------------

    def test_get_correct_answer_blocked_with_attempts_remaining(self):
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.max_attempts = 2
        self.xblock.attempts = 1
        response = self.xblock.get_correct_answer(self._request({}))
        self.assertEqual(response.json_body['result'], 'error')

    def test_get_correct_answer_blocked_when_show_answer_is_never(self):
        self.xblock.show_answer = 'never'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        response = self.xblock.get_correct_answer(self._request({}))
        self.assertEqual(response.json_body['result'], 'error')

    def test_get_correct_answer_success_when_exhausted(self):
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        response = self.xblock.get_correct_answer(self._request({}))
        body = response.json_body
        self.assertEqual(body['result'], 'success')
        self.assertEqual(body['connections'], {'0': 0, '1': 1, '2': 2, '3': 3})

    def test_get_correct_answer_empty_when_no_groups_configured(self):
        self.xblock.correct_connections = []
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.max_attempts = 1
        self.xblock.attempts = 1
        response = self.xblock.get_correct_answer(self._request({}))
        body = response.json_body
        self.assertEqual(body['result'], 'success')
        self.assertEqual(body['connections'], {})

    # -- studio_submit --------------------------------------------------------

    def test_studio_submit_updates_basic_fields(self):
        response = self.xblock.studio_submit(self._request({
            'display_name': 'Nuevo nombre',
            'left_column_text': 'Izquierda',
            'right_column_text': 'Derecha',
        }))
        self.assertEqual(response.json_body['result'], 'success')
        self.assertEqual(self.xblock.display_name, 'Nuevo nombre')
        self.assertEqual(self.xblock.left_column_text, 'Izquierda')
        self.assertEqual(self.xblock.right_column_text, 'Derecha')

    def test_studio_submit_converts_items_lists_to_dicts(self):
        self.xblock.studio_submit(self._request({
            'left_items': ['uno', 'dos'],
            'right_items': ['tres'],
        }))
        self.assertEqual(
            self.xblock.left_items,
            {'0': {'content': 'uno'}, '1': {'content': 'dos'}},
        )
        self.assertEqual(self.xblock.right_items, {'0': {'content': 'tres'}})

    def test_studio_submit_normalizes_correct_connections(self):
        self.xblock.studio_submit(self._request({
            'correct_connections': [
                {0: '1', '2': 3},
                {'0': 'no-numero'},
                'no-es-dict',
            ],
        }))
        self.assertEqual(
            self.xblock.correct_connections,
            [{'0': 1, '2': 3}, {}],
        )

    def test_studio_submit_ignores_non_list_correct_connections(self):
        original = self.xblock.correct_connections
        self.xblock.studio_submit(self._request({'correct_connections': {'not': 'a-list'}}))
        self.assertEqual(self.xblock.correct_connections, original)

    def test_studio_submit_updates_weight_and_max_attempts(self):
        self.xblock.studio_submit(self._request({'weight': 5, 'max_attempts': 3}))
        self.assertEqual(self.xblock.weight, 5)
        self.assertEqual(self.xblock.max_attempts, 3)

    def test_studio_submit_allows_zero_max_attempts_for_unlimited(self):
        self.xblock.max_attempts = 5
        self.xblock.studio_submit(self._request({'max_attempts': 0}))
        self.assertEqual(self.xblock.max_attempts, 0)

    def test_studio_submit_ignores_missing_weight_and_max_attempts(self):
        self.xblock.weight = 9
        self.xblock.max_attempts = 9
        self.xblock.studio_submit(self._request({}))
        self.assertEqual(self.xblock.weight, 9)
        self.assertEqual(self.xblock.max_attempts, 9)

    def test_studio_submit_updates_valid_colors(self):
        self.xblock.studio_submit(self._request({
            'connect_color': '#111111',
            'correct_color': '#222222',
            'wrong_color': '#333333',
            'corrected_color': '#444444',
        }))
        self.assertEqual(self.xblock.connect_color, '#111111')
        self.assertEqual(self.xblock.correct_color, '#222222')
        self.assertEqual(self.xblock.wrong_color, '#333333')
        self.assertEqual(self.xblock.corrected_color, '#444444')

    def test_studio_submit_keeps_previous_color_on_invalid_input(self):
        self.xblock.connect_color = '#abcdef'
        self.xblock.studio_submit(self._request({'connect_color': 'not-a-color'}))
        self.assertEqual(self.xblock.connect_color, '#abcdef')

    def test_studio_submit_updates_show_answer_when_valid(self):
        self.xblock.studio_submit(self._request({'show_answer': 'never'}))
        self.assertEqual(self.xblock.show_answer, 'never')

    def test_studio_submit_ignores_invalid_show_answer(self):
        self.xblock.show_answer = 'when_attempts_run_out'
        self.xblock.studio_submit(self._request({'show_answer': 'algo-invalido'}))
        self.assertEqual(self.xblock.show_answer, 'when_attempts_run_out')


class TestConnectWithLineDefaults(unittest.TestCase):
    """Valores por defecto del bloque recién creado, sin datos guardados."""

    @classmethod
    def make_an_xblock(cls, **kw):
        course_id = SlashSeparatedCourseKey('foo', 'bar', 'baz')
        runtime = Mock(
            course_id=course_id,
            service=Mock(return_value=Mock(_catalog={})),
            publish=Mock(),
        )
        scope_ids = Mock()
        field_data = DictFieldData(kw)
        xblock = ConnectWithLineXBlock(runtime, field_data, scope_ids)
        xblock.xmodule_runtime = runtime
        return xblock

    def setUp(self):
        self.xblock = self.make_an_xblock()

    def test_defaults(self):
        self.assertEqual(self.xblock.display_name, 'Une con una linea')
        self.assertEqual(self.xblock.attempts, 0)
        self.assertEqual(self.xblock.max_attempts, 0)
        self.assertEqual(self.xblock.score, 0.0)
        self.assertEqual(self.xblock.weight, 1)
        self.assertEqual(self.xblock.user_connections, {})
        self.assertEqual(self.xblock.max_score(), 1)
        self.assertIn('0', self.xblock.left_items)
        self.assertIn('0', self.xblock.right_items)

    def test_default_correct_connections_matches_default_items(self):
        default_answer = {'0': 0, '1': 1, '2': 2, '3': 3}
        self.assertTrue(self.xblock._is_correct(default_answer))


if __name__ == '__main__':
    unittest.main()
