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

    var handlerUrl = runtime.handlerUrl(element, 'submit_answer');

    var stage;

    // conexiones activas: { leftIndex: rightIndex }
    var conexiones = {};

    // resultado por conexion tras calificar: { leftIndex: true/false }
    var resultadosConexion = settings.connection_results || {};

    var connectColor = settings.connect_color || '#2c7be5';
    var correctColor = settings.correct_color || '#27ae60';
    var wrongColor = settings.wrong_color || '#e74c3c';
    var correctedColor = settings.correctedColor || '#9400a1';

    var seleccionActual = null; // { side: 'left'/'right', index: n }
    var attempts = settings.attempts || 0;
    var maxAttempts = settings.max_attempts || 0;
    var bloqueado = $block.hasClass('cwl-bloqueado');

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

    function redibujarLineas() {
        stage.removeAllChildren();

        for (var leftIndex in conexiones) {
            if (!conexiones.hasOwnProperty(leftIndex)) continue;
            var rightIndex = conexiones[leftIndex];

            var p1 = getPuntoConector('left', leftIndex);
            var p2 = getPuntoConector('right', rightIndex);

            var linea = new createjs.Shape();
            linea.graphics
                .setStrokeStyle(3, 'round')
                .beginStroke(colorDeConexion(leftIndex))
                .moveTo(p1.x, p1.y)
                .lineTo(p2.x, p2.y);
            stage.addChild(linea);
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
            url: handlerUrl,
            data: JSON.stringify({ connections: conexiones }),
            success: function (response) {
                if (response.result === 'success') {
                    attempts = response.attempts;
                    maxAttempts = response.max_attempts;
                    resultadosConexion = response.connection_results || {};

                    $block.removeClass('correct incorrect unanswered')
                        .addClass(response.is_correct ? 'correct' : 'incorrect');
                    $resultado
                        .css('color', response.is_correct ? correctColor : wrongColor)
                        .text(response.is_correct ? '¡Correcto!' : 'Incorrecto');

                    actualizarFeedback();
                    actualizarEstadosVisuales();
                    redibujarLineas();

                    if (maxAttempts > 0 && attempts >= maxAttempts) {
                        bloquearInteraccion();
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

    $block.find('.cwl-celda').on('click', manejarClickCelda);

    $enviarBtn.on('click', enviarRespuesta);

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

    ajustarCanvas();
    actualizarEstadosVisuales();
    redibujarLineas();
}
