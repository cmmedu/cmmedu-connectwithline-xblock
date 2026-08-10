/* JS for ConnectWithLineXBlock */
function ConnectWithLineXBlock(runtime, element, settings) {
    'use strict';

    settings = settings || {};

    var $block = $(element).find('.connectwithline_block');
    var $tablero = $block.find('.cwl-tablero');
    var $canvas = $block.find('.cwl-line-canvas');
    var $enviarBtn = $block.find('.cwl-enviar-btn');
    var $limpiarBtn = $block.find('.cwl-limpiar-btn');
    var $feedback = $block.find('.cwl-submission-feedback');
    var $resultado = $block.find('.cwl-resultado');
    // Elemento oculto usado solo para integracion con Eol Conditional.
    var $statusDiv = $block.find('.status');
    var connectwithline_id = "connectwithline_" + settings.sublocation;

    function $verRespuestaBtn() {
        return $block.find('.cwl-ver-respuesta-btn');
    }

    function asegurarBotonVerRespuesta() {
        if ($verRespuestaBtn().length) {
            return;
        }
        $('<button class="cwl-ver-respuesta-btn">Ver respuesta</button>').appendTo($block.find('.cwl-submit-box'));
    }

    var submitUrl = runtime.handlerUrl(element, 'submit_answer');
    var correctAnswerUrl = runtime.handlerUrl(element, 'get_correct_answer');
    var getStateUrl = runtime.handlerUrl(element, 'get_state');

    var stage;

    // conexiones activas: { leftIndex: rightIndex }
    var conexiones = {};

    // resultado por conexion tras calificar: { leftIndex: true/false }
    var resultadosConexion = settings.connection_results || {};

    var connectColor = settings.connect_color || '#2c7be5';
    var correctColor = settings.correct_color || '#27ae60';
    var wrongColor = settings.wrong_color || '#e74c3c';
    var correctedColor = settings.corrected_color || '#9400a1';
    var showAnswerSetting = settings.show_answer || 'never';

    var seleccionActual = null; // { side: 'left'/'right', index: n }
    var attempts = settings.attempts || 0;
    var maxAttempts = settings.max_attempts || 0;
    var bloqueado = $block.hasClass('cwl-bloqueado');

    // respuesta correcta revelada (solo tras pedirla al servidor): { leftIndex: rightIndex }
    var respuestaRevelada = null;
    var mostrandoRespuesta = false;

    // restaurar conexiones guardadas del ultimo intento
    if (settings.user_connections) {
        for (var leftKey in settings.user_connections) {
            if (settings.user_connections.hasOwnProperty(leftKey)) {
                conexiones[leftKey] = String(settings.user_connections[leftKey]);
            }
        }
    }

    function colorDeConexion(leftIndex) {
        if (resultadosConexion.hasOwnProperty(leftIndex)) {
            return resultadosConexion[leftIndex] ? correctColor : wrongColor;
        }
        return connectColor;
    }

    function ajustarCanvas() {
        var w = $tablero.outerWidth();
        var h = $tablero.outerHeight();
        $canvas.attr('width', w).attr('height', h);
        stage = new createjs.Stage($canvas.get(0));
    }

    // obtiene el punto (x,y) del conector de una celda, relativo al tablero
    function getPuntoConector(side, index) {
        var $celda = $block.find('.cwl-celda[data-side="' + side + '"][data-index="' + index + '"]');
        var $conector = $celda.find('.cwl-conector');
        var offset = $conector.offset();
        var offsetTablero = $tablero.offset();
        return {
            x: offset.left - offsetTablero.left + $conector.outerWidth() / 2,
            y: offset.top - offsetTablero.top + $conector.outerHeight() / 2
        };
    }

    function dibujarLinea(leftIndex, rightIndex, color, discontinua) {
        var p1 = getPuntoConector('left', leftIndex);
        var p2 = getPuntoConector('right', rightIndex);

        var linea = new createjs.Shape();
        linea.graphics.setStrokeStyle(3, 'round');
        if (discontinua) {
            linea.graphics.setStrokeDash([8, 6]);
        }
        linea.graphics
            .beginStroke(color)
            .moveTo(p1.x, p1.y)
            .lineTo(p2.x, p2.y);
        stage.addChild(linea);
    }

    function redibujarLineas() {
        if (!stage) {
            return;
        }
        stage.removeAllChildren();

        for (var leftIndex in conexiones) {
            if (!conexiones.hasOwnProperty(leftIndex)) continue;
            dibujarLinea(leftIndex, conexiones[leftIndex], colorDeConexion(leftIndex), false);
        }

        if (mostrandoRespuesta && respuestaRevelada) {
            for (var respLeftIndex in respuestaRevelada) {
                if (!respuestaRevelada.hasOwnProperty(respLeftIndex)) continue;
                dibujarLinea(respLeftIndex, respuestaRevelada[respLeftIndex], correctedColor, true);
            }
        }

        stage.update();
    }

    function actualizarEstadosVisuales() {
        $block.find('.cwl-celda').removeClass('cwl-seleccionada cwl-conectada')
            .css('border-color', '')
            .find('.cwl-conector').css('background-color', '');

        for (var leftIndex in conexiones) {
            if (!conexiones.hasOwnProperty(leftIndex)) continue;
            var rightIndex = conexiones[leftIndex];
            var color = colorDeConexion(leftIndex);

            $block.find('.cwl-celda[data-side="left"][data-index="' + leftIndex + '"]')
                .addClass('cwl-conectada')
                .css('border-color', color)
                .find('.cwl-conector').css('background-color', color);
            $block.find('.cwl-celda[data-side="right"][data-index="' + rightIndex + '"]')
                .addClass('cwl-conectada')
                .css('border-color', color)
                .find('.cwl-conector').css('background-color', color);
        }

        if (seleccionActual) {
            $block.find('.cwl-celda[data-side="' + seleccionActual.side + '"][data-index="' + seleccionActual.index + '"]').addClass('cwl-seleccionada');
        }
    }

    // elimina cualquier conexion previa que use este lado/indice (para mantener relacion 1:1)
    function eliminarConexionesDe(side, index) {
        if (side === 'left') {
            delete conexiones[index];
        } else {
            for (var leftIndex in conexiones) {
                if (conexiones.hasOwnProperty(leftIndex) && String(conexiones[leftIndex]) === String(index)) {
                    delete conexiones[leftIndex];
                }
            }
        }
    }

    function manejarClickCelda() {
        if (bloqueado) {
            return;
        }

        var $celda = $(this);
        var side = $celda.data('side').toString();
        var index = $celda.data('index').toString();

        if (!seleccionActual) {
            // primera seleccion: guardamos el lado y limpiamos su conexion previa
            seleccionActual = { side: side, index: index };
            actualizarEstadosVisuales();
            return;
        }

        if (seleccionActual.side === side && seleccionActual.index === index) {
            // clic sobre la misma celda: deseleccionar
            seleccionActual = null;
            actualizarEstadosVisuales();
            return;
        }

        if (seleccionActual.side === side) {
            // se cambia la seleccion dentro del mismo lado
            seleccionActual = { side: side, index: index };
            actualizarEstadosVisuales();
            return;
        }

        // lados distintos: creamos la conexion
        var leftIndex = (side === 'left') ? index : seleccionActual.index;
        var rightIndex = (side === 'right') ? index : seleccionActual.index;

        // aseguramos relacion 1:1 maxima
        eliminarConexionesDe('left', leftIndex);
        eliminarConexionesDe('right', rightIndex);

        conexiones[leftIndex] = rightIndex;
        delete resultadosConexion[leftIndex];

        seleccionActual = null;
        actualizarEstadosVisuales();
        redibujarLineas();
    }

    function actualizarFeedback() {
        if (maxAttempts > 0) {
            var texto = 'Ha realizado ' + attempts + ' de ' + maxAttempts;
            texto += (maxAttempts === 1) ? ' intento' : ' intentos';
            $feedback.text(texto);
        }
    }

    function bloquearInteraccion() {
        bloqueado = true;
        $block.addClass('cwl-bloqueado');
        $enviarBtn.prop('disabled', true);
        $limpiarBtn.prop('disabled', true);
    }

    function enviarRespuesta() {
        if (bloqueado) {
            return;
        }

        $enviarBtn.prop('disabled', true);

        $.ajax({
            type: 'POST',
            url: submitUrl,
            data: JSON.stringify({ connections: conexiones }),
            success: function (response) {
                if (response.result === 'success') {
                    attempts = response.attempts;
                    maxAttempts = response.max_attempts;
                    resultadosConexion = response.connection_results || {};

                    $block.removeClass('correct incorrect unanswered')
                        .addClass(response.is_correct ? 'correct' : 'incorrect');
                    $statusDiv.removeClass('correct incorrect unanswered')
                        .addClass(response.is_correct ? 'correct' : 'incorrect');
                    $resultado
                        .css('color', response.is_correct ? correctColor : wrongColor)
                        .text(response.is_correct ? '¡Correcto!' : 'Incorrecto');

                    actualizarFeedback();
                    actualizarEstadosVisuales();
                    redibujarLineas();

                    if (maxAttempts > 0 && attempts >= maxAttempts) {
                        bloquearInteraccion();
                        if (!response.is_correct && showAnswerSetting === 'when_attempts_run_out') {
                            asegurarBotonVerRespuesta();
                        }
                    } else {
                        $enviarBtn.prop('disabled', false);
                    }
                } else {
                    $resultado.removeClass('cwl-correcto cwl-incorrecto').text(response.message || 'Error al enviar');
                    $enviarBtn.prop('disabled', false);
                }
            },
            error: function () {
                $resultado.removeClass('cwl-correcto cwl-incorrecto').text('Error al enviar la respuesta');
                $enviarBtn.prop('disabled', false);
            }
        });
    }

    function alternarRespuesta() {
        if (mostrandoRespuesta) {
            mostrandoRespuesta = false;
            $verRespuestaBtn().text('Ver respuesta');
            redibujarLineas();
            return;
        }

        if (respuestaRevelada) {
            mostrandoRespuesta = true;
            $verRespuestaBtn().text('Ocultar respuesta');
            redibujarLineas();
            return;
        }

        $verRespuestaBtn().prop('disabled', true);

        $.ajax({
            type: 'POST',
            url: correctAnswerUrl,
            data: JSON.stringify({}),
            success: function (response) {
                $verRespuestaBtn().prop('disabled', false);
                if (response.result === 'success') {
                    respuestaRevelada = response.connections || {};
                    mostrandoRespuesta = true;
                    $verRespuestaBtn().text('Ocultar respuesta');
                    redibujarLineas();
                } else {
                    $resultado.text(response.message || 'No se pudo obtener la respuesta');
                }
            },
            error: function () {
                $verRespuestaBtn().prop('disabled', false);
                $resultado.text('Error al obtener la respuesta');
            }
        });
    }

    // Refresca el estado desde el servidor y redibuja el bloque. Necesario
    // porque al cambiar de pestaña de secuencia dentro de edX el bloque no
    // se recarga, pero puede haber estado oculto (display:none) mientras el
    // usuario estaba en otra pestaña, dejando el canvas con medidas erroneas.
    function refreshStateFromServer() {
        $.ajax({
            type: 'POST',
            url: getStateUrl,
            data: JSON.stringify({}),
            success: function (response) {
                if (!response || response.result !== 'success') {
                    return;
                }

                conexiones = {};
                for (var leftKey in response.user_connections) {
                    if (response.user_connections.hasOwnProperty(leftKey)) {
                        conexiones[leftKey] = String(response.user_connections[leftKey]);
                    }
                }

                resultadosConexion = response.connection_results || {};
                attempts = response.attempts || 0;
                maxAttempts = response.max_attempts || 0;
                seleccionActual = null;
                respuestaRevelada = null;
                mostrandoRespuesta = false;

                $resultado.removeClass('cwl-correcto cwl-incorrecto');
                $block.removeClass('correct incorrect unanswered');
                $statusDiv.removeClass('correct incorrect unanswered');
                if (attempts > 0) {
                    var esCorrecto = (response.score || 0) >= 1;
                    $resultado.addClass(esCorrecto ? 'cwl-correcto' : 'cwl-incorrecto')
                        .text(esCorrecto ? '¡Correcto!' : 'Incorrecto');
                    $block.addClass(esCorrecto ? 'correct' : 'incorrect');
                    $statusDiv.addClass(esCorrecto ? 'correct' : 'incorrect');
                } else {
                    $resultado.text('');
                    $block.addClass('unanswered');
                    $statusDiv.addClass('unanswered');
                }

                actualizarFeedback();

                if (response.no_mas_intentos) {
                    bloquearInteraccion();
                } else {
                    bloqueado = false;
                    $block.removeClass('cwl-bloqueado');
                    $enviarBtn.prop('disabled', false);
                    $limpiarBtn.prop('disabled', false);
                }

                if (response.can_show_answer) {
                    asegurarBotonVerRespuesta();
                } else {
                    $verRespuestaBtn().remove();
                }
                $verRespuestaBtn().text('Ver respuesta').prop('disabled', false);

                ajustarCanvas();
                actualizarEstadosVisuales();
                redibujarLineas();

                renderMathForSpecificElements(connectwithline_id);
            },
            error: function () {
                console.error('[CMM-CONNECT-WITH-LINE] Error al refrescar el estado para ' + settings.sublocation);
            }
        });
    }

    // Detecta clicks en las pestañas de navegación de secuencia de edX
    // (las tabs de la unidad, no las pestañas del navegador).
    var sequenceTabHandler = function (event) {
        var $clickedElement = $(event.target);
        var isSequenceTab = $clickedElement.closest('#sequence-list').length > 0 &&
            $clickedElement.hasClass('nav-item');

        if (isSequenceTab) {
            setTimeout(refreshStateFromServer, 300);
        }
    };

    // Evento disparado por la navegación de secuencia de edX al cambiar de pestaña.
    var sequenceChangeHandler = function () {
        setTimeout(refreshStateFromServer, 300);
    };

    $(document).on('click', '#sequence-list .nav-item', sequenceTabHandler);
    $(element).on('sequence:change', sequenceChangeHandler);

    $block.find('.cwl-celda').on('click', manejarClickCelda);

    $enviarBtn.on('click', enviarRespuesta);

    $block.on('click', '.cwl-ver-respuesta-btn', alternarRespuesta);

    $limpiarBtn.on('click', function () {
        if (bloqueado) {
            return;
        }
        conexiones = {};
        resultadosConexion = {};
        seleccionActual = null;
        actualizarEstadosVisuales();
        redibujarLineas();
    });

    $(window).on('resize', function () {
        ajustarCanvas();
        redibujarLineas();
    });

    if (attempts > 0) {
        $resultado.css('color', (settings.score || 0) >= 1 ? correctColor : wrongColor);
    }

    function inicializar() {
        ajustarCanvas();
        actualizarEstadosVisuales();
        redibujarLineas();
    }

    // se difiere al siguiente ciclo para asegurar que el tablero ya tenga
    // su tamaño y posicion definitivos (el layout puede no estar listo
    // todavia en el momento en que el runtime ejecuta este script).
    setTimeout(inicializar, 0);

    function renderMathForSpecificElements(id) {
        //console.log("Render mathjax in " + id)
        console.log("[CMM-CONNECT-WITH-LINE] Render mathjax in " + id)
        if (typeof MathJax !== "undefined") {
            var $connlin = $('#' + id);
            console.log("[CMM-CONNECT-WITH-LINE] encontrado " + $connlin)
            //console.log($ordtab)
            if ($connlin.length) {
                $connlin.find('.cwl-tabla-emparejar').each(function (index, connlinelem) {
                    MathJax.Hub.Queue(["Typeset", MathJax.Hub, connlinelem]);
                });
            }
        } else {
            console.warn("[CMM-CONNECT-WITH-LINE] MathJax no está cargado.");
        }
    }

    renderMathForSpecificElements(connectwithline_id);


}
