#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Bloque une con una linea"""

import pkg_resources

from xblock.core import XBlock
from xblock.fields import String, Scope
from xblock.fragment import Fragment
from xblockutils.resources import ResourceLoader

loader = ResourceLoader(__name__)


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
        help="Texto que se mostrará en la parte superior de la columna izquierda.",
        scope=Scope.settings,
        default="Valor de x"
    )

    right_column_text = String(
        display_name="Texto superior columna derecha",
        help="Texto que se mostrará en la parte superior de la columna derecha.",
        scope=Scope.settings,
        default="Imagen y"
    )

    editable_fields = ('display_name', 'left_column_text', 'right_column_text')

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
    ):
        """
        Create a fragment for display.
        """
        fragment = Fragment(rendered_template)
        for item in additional_css:
            fragment.add_css(self.resource_string(item))
        for item in additional_js:
            fragment.add_javascript(self.resource_string(item))
        fragment.initialize_js(initialize_js_func)
        return fragment

    def student_view(self, context=None):
        """
        Vista estudiante.
        """
        template = loader.render_django_template(
            'public/html/connectwithline.html',
            context={
                'display_name': self.display_name,
                'left_column_text': self.left_column_text,
                'right_column_text': self.right_column_text,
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
        )
        # createjs is not bundled with the block; jQuery is already provided by the LMS.
        fragment.add_javascript_url('https://code.createjs.com/createjs-2015.11.26.min.js')
        return fragment

    def studio_view(self, context=None):
        """
        Vista de edición en Studio.
        """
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
        return {'result': 'success'}

    @staticmethod
    def workbench_scenarios():
        """A canned scenario for display in the workbench."""
        return [
            ("ConnectWithLineXBlock",
             """<connectwithline/>
             """),
        ]
