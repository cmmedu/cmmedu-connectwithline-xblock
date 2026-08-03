/* JS for ConnectWithLineXBlock */
function ConnectWithLineXBlock(runtime, element) {
    'use strict';

    var $block = $(element).find('.connectwithline_block');
    var $tablero = $block.find('.cwl-tablero');
    var $canvas = $block.find('.cwl-line-canvas');

    var stage;

    // conexiones activas: { leftIndex: rightIndex }
    var conexiones = {};

    // paleta de colores para diferenciar las lineas
    var colores = ['#e74c3c', '#2c7be5', '#27ae60', '#f39c12', '#8e44ad', '#16a085'];

    var seleccionActual = null; // { side: 'left'/'right', index: n }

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

        var i = 0;
        for (var leftIndex in conexiones) {
            if (!conexiones.hasOwnProperty(leftIndex)) continue;
            var rightIndex = conexiones[leftIndex];

            var p1 = getPuntoConector('left', leftIndex);
            var p2 = getPuntoConector('right', rightIndex);

            var color = colores[i % colores.length];

            var linea = new createjs.Shape();
            linea.graphics
                .setStrokeStyle(3, 'round')
                .beginStroke(color)
                .moveTo(p1.x, p1.y)
                .lineTo(p2.x, p2.y);
            stage.addChild(linea);

            i++;
        }

        stage.update();
    }

    function actualizarEstadosVisuales() {
        $block.find('.cwl-celda').removeClass('cwl-seleccionada cwl-conectada');

        for (var leftIndex in conexiones) {
            if (!conexiones.hasOwnProperty(leftIndex)) continue;
            var rightIndex = conexiones[leftIndex];
            $block.find('.cwl-celda[data-side="left"][data-index="' + leftIndex + '"]').addClass('cwl-conectada');
            $block.find('.cwl-celda[data-side="right"][data-index="' + rightIndex + '"]').addClass('cwl-conectada');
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

        seleccionActual = null;
        actualizarEstadosVisuales();
        redibujarLineas();

        // TO-DO (next steps): persistir `conexiones` via un XBlock JSON handler
        // en vez de solo mantener el estado en memoria del navegador.
    }

    $block.find('.cwl-celda').on('click', manejarClickCelda);

    $block.find('.cwl-limpiar-btn').on('click', function () {
        conexiones = {};
        seleccionActual = null;
        actualizarEstadosVisuales();
        redibujarLineas();
    });

    $(window).on('resize', function () {
        ajustarCanvas();
        redibujarLineas();
    });

    ajustarCanvas();
}
