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

    editable_fields = ('display_name',)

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
            context={'display_name': self.display_name},
            i18n_service=self.runtime.service(self, 'i18n'),
        )
        return self.build_fragment(
            template,
            initialize_js_func='ConnectWithLineXBlock',
            additional_css=[
                'public/css/connectwithline.css',
            ],
            additional_js=[
                'public/js/connectwithline.js',
            ],
        )

    @staticmethod
    def workbench_scenarios():
        """A canned scenario for display in the workbench."""
        return [
            ("ConnectWithLineXBlock",
             """<connectwithline/>
             """),
        ]
