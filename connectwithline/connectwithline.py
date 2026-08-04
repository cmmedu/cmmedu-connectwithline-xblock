#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Bloque une con una linea"""

import re

import pkg_resources

from xblock.core import XBlock
from xblock.fields import String, Scope, Dict, Integer, Float, List
from xblock.fragment import Fragment
from xblockutils.resources import ResourceLoader

loader = ResourceLoader(__name__)


class ConnectionsGroupsList(List):
    """
    List field that also accepts a single dict, upgrading it to a one-item list.

    Older instances of this XBlock stored `correct_connections` as a plain dict
    (a single combination). Reading that legacy value through a plain `List`
    field raises `TypeError: Value stored in a List must be None or a list`, so
    this subclass coerces it here, transparently, the first time it's read.
    """

    def from_json(self, values):
        if isinstance(values, dict):
            values = [values]
        return super(ConnectionsGroupsList, self).from_json(values)


@XBlock.needs('i18n')
class ConnectWithLineXBlock(XBlock):

    display_name = String(
        display_name="Display Name",
        help="Nombre del componente en el curso.",
        scope=Scope.settings,
        default="Une con una linea"
    )

    left_column_text = String(
        display_name="Texto superior columna izquierda",
        help="Texto que se mostrará en la parte superior de la columna izquierda. El contenido puede incluir HTML.",
        scope=Scope.settings,
        default="Columna I"
    )

    right_column_text = String(
        display_name="Texto superior columna derecha",
        help="Texto que se mostrará en la parte superior de la columna derecha. El contenido puede incluir HTML.",
        scope=Scope.settings,
        default="Columna II"
    )

    left_items = Dict(
        display_name="Elementos columna izquierda",
        help="Elementos de la columna izquierda. El contenido puede incluir HTML.",
        scope=Scope.settings,
        default={
            "0": {"content": "celda I 1"},
            "1": {"content": "celda I 2"},
            "2": {"content": "celda I 3"},
            "3": {"content": "celda I 4"},
        }
    )

    right_items = Dict(
        display_name="Elementos columna derecha",
        help="Elementos de la columna derecha. El contenido puede incluir HTML.",
        scope=Scope.settings,
        default={
            "0": {"content": "celda II 1"},
            "1": {"content": "celda II 2"},
            "2": {"content": "celda II 3"},
            "3": {"content": "celda II 4"},
        }
    )

    connect_color = String(
        display_name="Color de conexión",
        help="Color de las líneas y celdas mientras el estudiante conecta elementos, antes de calificar. Formato hexadecimal, por ejemplo #2c7be5.",
        scope=Scope.settings,
        default="#2c7be5"
    )

    correct_color = String(
        display_name="Color de conexión correcta",
        help="Color de las líneas y celdas para las conexiones correctas después de calificar. Formato hexadecimal, por ejemplo #27ae60.",
        scope=Scope.settings,
        default="#27ae60"
    )

    wrong_color = String(
        display_name="Color de conexión incorrecta",
        help="Color de las líneas y celdas para las conexiones incorrectas después de calificar. Formato hexadecimal, por ejemplo #e74c3c.",
        scope=Scope.settings,
        default="#e74c3c"
    )

    corrected_color = String(
        display_name="Color de conexión corregida (mosrar respuestras)",
        help="Color de las líneas y celdas para las conexiones incorrectas después de calificar. Formato hexadecimal, por ejemplo #e74c3c.",
        scope=Scope.settings,
        default="#9400a1"
    )

    correct_connections = ConnectionsGroupsList(
        display_name="Conexiones correctas",
        help="Lista de combinaciones válidas. Cada combinación asocia, para cada índice de la columna izquierda, el índice de la columna derecha con el que debe conectarse. Basta con que el estudiante acierte una de las combinaciones.",
        scope=Scope.settings,
        default=[{"0": 0, "1": 1, "2": 2, "3": 3}]
    )

    show_answer = String(
        display_name="Mostrar respuesta",
        help="Controla cuándo se muestra el botón para revelar la respuesta correcta.",
        scope=Scope.settings,
        default="when_attempts_run_out",
        values=[
            {"display_name": "Cuando se agotan los intentos", "value": "when_attempts_run_out"},
            {"display_name": "Nunca", "value": "never"}
        ]
    )

    user_connections = Dict(
        default={},
        scope=Scope.user_state,
        help="Conexiones guardadas del último intento del estudiante."
    )

    score = Float(
        default=0.0,
        scope=Scope.user_state,
    )

    attempts = Integer(
        display_name='Intentos',
        help='Cuántas veces el estudiante ha intentado responder',
        default=0,
        values={'min': 0},
        scope=Scope.user_state,
    )

    max_attempts = Integer(
        display_name='Nro. de Intentos',
        help='Entero que representa cuántas veces se puede responder el problema, 0 para intentos ilimitados',
        default=0,
        values={'min': 0},
        scope=Scope.settings,
    )

    weight = Integer(
        display_name='Peso',
        help='Entero que representa el peso del problema',
        default=1,
        values={'min': 0},
        scope=Scope.settings,
    )

    has_score = True
    icon_class = "problem"

    editable_fields = (
        'display_name', 'left_column_text', 'right_column_text',
        'left_items', 'right_items', 'weight', 'max_attempts',
        'connect_color', 'correct_color', 'wrong_color', 'corrected_color',
        'show_answer',
    )

    @staticmethod
    def normalize_color(value, default):
        """
        Returns a safe #rgb or #rrggbb color, or `default` if `value` isn't a valid hex color.
        """
        candidate = str(value).strip() if value is not None else ''
        if re.match(r'^#[0-9a-fA-F]{3}$', candidate) or re.match(r'^#[0-9a-fA-F]{6}$', candidate):
            return candidate
        return default

    def _get_correct_connections_groups(self):
        """
        Devuelve la lista de combinaciones correctas, normalizadas a {str: int}.
        """
        groups = []
        for group in self.correct_connections:
            if not isinstance(group, dict):
                continue
            normalized_group = {}
            for key, value in group.items():
                try:
                    normalized_group[str(key)] = int(value)
                except (TypeError, ValueError):
                    continue
            groups.append(normalized_group)
        return groups

    def _is_correct(self, connections):
        """
        El intento es correcto si coincide exactamente con alguna combinación válida.
        """
        return connections in self._get_correct_connections_groups()

    def _evaluate_connections(self, connections):
        """
        Compara las conexiones dadas contra la combinación correcta más parecida,
        indice por indice, para poder resaltar cada linea individualmente.
        """
        groups = self._get_correct_connections_groups()
        if not groups:
            return {left_index: False for left_index in connections}

        best_group = groups[0]
        best_matches = -1
        for group in groups:
            if connections == group:
                best_group = group
                break
            matches = sum(1 for left_index, right_index in connections.items() if group.get(left_index) == right_index)
            if matches > best_matches:
                best_matches = matches
                best_group = group

        return {
            left_index: (best_group.get(left_index) == right_index)
            for left_index, right_index in connections.items()
        }

    def resource_string(self, path):
        """Handy helper for getting resources from our kit."""
        data = pkg_resources.resource_string(__name__, path)
        return data.decode("utf8")

    def build_fragment(
            self,
            rendered_template,
            initialize_js_func,
            additional_css=[],
            additional_js=[],
            json_args=None,
    ):
        """
        Create a fragment for display.
        """
        fragment = Fragment(rendered_template)
        for item in additional_css:
            fragment.add_css(self.resource_string(item))
        for item in additional_js:
            fragment.add_javascript(self.resource_string(item))
        if json_args is not None:
            fragment.initialize_js(initialize_js_func, json_args=json_args)
        else:
            fragment.initialize_js(initialize_js_func)
        return fragment

    def student_view(self, context=None):
        """
        Vista estudiante.
        """
        texto_intentos = ''
        no_mas_intentos = False
        if self.max_attempts and self.max_attempts > 0:
            texto_intentos = "Ha realizado " + str(self.attempts) + " de " + str(self.max_attempts)
            texto_intentos += " intento" if self.max_attempts == 1 else " intentos"
            if self.attempts >= self.max_attempts:
                no_mas_intentos = True

        indicator_class = 'correct' if self.score >= 1.0 else 'incorrect' if self.attempts > 0 else 'unanswered'

        connection_results = {}
        if self.attempts > 0:
            connection_results = self._evaluate_connections(self.user_connections)

        can_show_answer = (
            self.show_answer == 'when_attempts_run_out'
            and no_mas_intentos
            and self.score < 1.0
        )

        template = loader.render_django_template(
            'public/html/connectwithline.html',
            context={
                'display_name': self.display_name,
                'left_column_text': self.left_column_text,
                'right_column_text': self.right_column_text,
                'left_items': self.left_items,
                'right_items': self.right_items,
                'sublocation': str(self.location).split('@')[-1],
                'score': self.score,
                'attempts': self.attempts,
                'max_attempts': self.max_attempts,
                'texto_intentos': texto_intentos,
                'no_mas_intentos': no_mas_intentos,
                'indicator_class': indicator_class,
                'can_show_answer': can_show_answer,
            },
            i18n_service=self.runtime.service(self, 'i18n'),
        )
        fragment = self.build_fragment(
            template,
            initialize_js_func='ConnectWithLineXBlock',
            additional_css=[
                'public/css/connectwithline.css',
            ],
            additional_js=[
                'public/js/connectwithline.js',
            ],
            json_args={
                'user_connections': self.user_connections,
                'connection_results': connection_results,
                'score': self.score,
                'attempts': self.attempts,
                'max_attempts': self.max_attempts,
                'connect_color': self.normalize_color(self.connect_color, '#2c7be5'),
                'correct_color': self.normalize_color(self.correct_color, '#27ae60'),
                'wrong_color': self.normalize_color(self.wrong_color, '#e74c3c'),
                'corrected_color': self.normalize_color(self.corrected_color, '#9400a1'),
                'show_answer': self.show_answer,
            },
        )
        # createjs is not bundled with the block; jQuery is already provided by the LMS.
        fragment.add_javascript_url('https://code.createjs.com/createjs-2015.11.26.min.js')
        return fragment

    def studio_view(self, context=None):
        """
        Vista de edición en Studio.
        """
        groups = self._get_correct_connections_groups() or [{}]
        answer_key_groups = []
        for group in groups:
            rows = []
            for key, item in self.left_items.items():
                right_index = group.get(key)
                rows.append({
                    'key': key,
                    'content': item.get('content', ''),
                    'correct_right_index': right_index if right_index is not None else '',
                })
            answer_key_groups.append(rows)

        studio_context = {
            'display_name': {
                'value': self.display_name,
                'display_name': self.fields['display_name'].display_name,
                'help': self.fields['display_name'].help,
            },
            'left_column_text': {
                'value': self.left_column_text,
                'display_name': self.fields['left_column_text'].display_name,
                'help': self.fields['left_column_text'].help,
            },
            'right_column_text': {
                'value': self.right_column_text,
                'display_name': self.fields['right_column_text'].display_name,
                'help': self.fields['right_column_text'].help,
            },
            'left_items': {
                'value': self.left_items,
                'display_name': self.fields['left_items'].display_name,
                'help': self.fields['left_items'].help,
            },
            'right_items': {
                'value': self.right_items,
                'display_name': self.fields['right_items'].display_name,
                'help': self.fields['right_items'].help,
            },
            'weight': {
                'value': self.weight,
                'display_name': self.fields['weight'].display_name,
                'help': self.fields['weight'].help,
            },
            'max_attempts': {
                'value': self.max_attempts,
                'display_name': self.fields['max_attempts'].display_name,
                'help': self.fields['max_attempts'].help,
            },
            'connect_color': {
                'value': self.normalize_color(self.connect_color, '#2c7be5'),
                'display_name': self.fields['connect_color'].display_name,
                'help': self.fields['connect_color'].help,
            },
            'correct_color': {
                'value': self.normalize_color(self.correct_color, '#27ae60'),
                'display_name': self.fields['correct_color'].display_name,
                'help': self.fields['correct_color'].help,
            },
            'wrong_color': {
                'value': self.normalize_color(self.wrong_color, '#e74c3c'),
                'display_name': self.fields['wrong_color'].display_name,
                'help': self.fields['wrong_color'].help,
            },
            'corrected_color': {
                'value': self.normalize_color(self.corrected_color, '#9400a1'),
                'display_name': self.fields['corrected_color'].display_name,
                'help': self.fields['corrected_color'].help,
            },
            'show_answer': {
                'value': self.show_answer,
                'display_name': self.fields['show_answer'].display_name,
                'help': self.fields['show_answer'].help,
            },
            'answer_key_groups': answer_key_groups,
        }
        template = loader.render_django_template(
            'public/html/connectwithline_studio.html',
            context=studio_context,
            i18n_service=self.runtime.service(self, 'i18n'),
        )
        fragment = self.build_fragment(
            template,
            initialize_js_func='ConnectWithLineXBlockStudio',
            additional_css=[
                'public/css/connectwithline_studio.css',
            ],
            additional_js=[
                'public/js/connectwithline_studio.js',
            ],
        )
        return fragment

    @XBlock.json_handler
    def studio_submit(self, data, suffix=''):
        """
        Guarda los cambios realizados en la vista de edición de Studio.
        """
        self.display_name = data.get('display_name', self.display_name)
        self.left_column_text = data.get('left_column_text', self.left_column_text)
        self.right_column_text = data.get('right_column_text', self.right_column_text)

        left_items = data.get('left_items')
        if isinstance(left_items, list):
            self.left_items = {str(i): {'content': content} for i, content in enumerate(left_items)}

        right_items = data.get('right_items')
        if isinstance(right_items, list):
            self.right_items = {str(i): {'content': content} for i, content in enumerate(right_items)}

        correct_connections = data.get('correct_connections')
        if isinstance(correct_connections, list):
            normalized_groups = []
            for group in correct_connections:
                if not isinstance(group, dict):
                    continue
                normalized_group = {}
                for key, value in group.items():
                    try:
                        normalized_group[str(key)] = int(value)
                    except (TypeError, ValueError):
                        continue
                normalized_groups.append(normalized_group)
            self.correct_connections = normalized_groups

        if data.get('weight') is not None and int(data.get('weight')) >= 0:
            self.weight = int(data.get('weight'))
        if data.get('max_attempts') is not None and int(data.get('max_attempts')) >= 0:
            self.max_attempts = int(data.get('max_attempts'))

        self.connect_color = self.normalize_color(data.get('connect_color'), self.connect_color)
        self.correct_color = self.normalize_color(data.get('correct_color'), self.correct_color)
        self.wrong_color = self.normalize_color(data.get('wrong_color'), self.wrong_color)
        self.corrected_color = self.normalize_color(data.get('corrected_color'), self.corrected_color)

        if data.get('show_answer') in ('when_attempts_run_out', 'never'):
            self.show_answer = data.get('show_answer')

        return {'result': 'success'}

    @XBlock.json_handler
    def submit_answer(self, data, suffix=''):
        """
        Guarda las conexiones enviadas por el estudiante y califica el intento.
        """
        if self.max_attempts and self.attempts >= self.max_attempts:
            return {'result': 'error', 'message': 'No hay más intentos disponibles'}

        connections = data.get('connections', {})
        if not isinstance(connections, dict):
            return {'result': 'error', 'message': 'Formato de respuesta inválido'}

        normalized_connections = {}
        for left_index, right_index in connections.items():
            try:
                normalized_connections[str(left_index)] = int(right_index)
            except (TypeError, ValueError):
                return {'result': 'error', 'message': 'Formato de respuesta inválido'}

        self.user_connections = normalized_connections
        self.attempts += 1

        is_correct = self._is_correct(normalized_connections)
        self.score = 1.0 if is_correct else 0.0

        weighted_score = float(self.weight) * self.score
        self.runtime.publish(self, 'grade', {
            'value': weighted_score,
            'max_value': self.weight,
        })

        return {
            'result': 'success',
            'is_correct': is_correct,
            'score': self.score,
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'connections': self.user_connections,
            'connection_results': self._evaluate_connections(normalized_connections),
        }

    @XBlock.json_handler
    def get_state(self, data, suffix=''):
        """
        Devuelve el estado actual del estudiante para refrescar la interfaz sin
        recargar la página, por ejemplo al cambiar de pestaña de secuencia
        dentro de la misma unidad de edX.
        """
        no_mas_intentos = bool(self.max_attempts) and self.attempts >= self.max_attempts

        texto_intentos = ''
        if self.max_attempts and self.max_attempts > 0:
            texto_intentos = "Ha realizado " + str(self.attempts) + " de " + str(self.max_attempts)
            texto_intentos += " intento" if self.max_attempts == 1 else " intentos"

        connection_results = {}
        if self.attempts > 0:
            connection_results = self._evaluate_connections(self.user_connections)

        can_show_answer = (
            self.show_answer == 'when_attempts_run_out'
            and no_mas_intentos
            and self.score < 1.0
        )

        return {
            'result': 'success',
            'user_connections': self.user_connections,
            'connection_results': connection_results,
            'score': self.score,
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'no_mas_intentos': no_mas_intentos,
            'texto_intentos': texto_intentos,
            'can_show_answer': can_show_answer,
        }

    @XBlock.json_handler
    def get_correct_answer(self, data, suffix=''):
        """
        Devuelve una combinación correcta para revelarla al estudiante, solo si
        ya no le quedan intentos y el ajuste "Mostrar respuesta" lo permite.
        """
        no_mas_intentos = bool(self.max_attempts) and self.attempts >= self.max_attempts
        if self.show_answer != 'when_attempts_run_out' or not no_mas_intentos:
            return {'result': 'error', 'message': 'La respuesta no está disponible'}

        groups = self._get_correct_connections_groups()
        connections = groups[0] if groups else {}
        return {'result': 'success', 'connections': connections}

    def max_score(self):
        """
        Return the maximum score possible.
        """
        return self.weight if self.has_score else None

    @staticmethod
    def workbench_scenarios():
        """A canned scenario for display in the workbench."""
        return [
            ("ConnectWithLineXBlock",
             """<connectwithline/>
             """),
        ]
