/* JS for ConnectWithLineXBlock studio view */
function ConnectWithLineXBlockStudio(runtime, element) {
    'use strict';

    var $element = $(element);
    var $saveButton = $element.find('.save-button');
    var $cancelButton = $element.find('.cancel-button');
    var $errorMessage = $element.find('.xblock-editor-error-message');
    var $answerKeyGroups = $element.find('.answer-key-groups');

    function getRowsContainer(side) {
        return $element.find('.table-rows-container[data-side="' + side + '"] .table-rows');
    }

    function renumberRows(side) {
        getRowsContainer(side).find('.table-row').each(function (index) {
            $(this).attr('data-row-id', index);
            $(this).find('.row-content p').text('Elemento ' + index + ':');
        });
    }

    function truncate(text, length) {
        var plain = (text || '').replace(/<[^>]*>/g, '');
        if (plain.length > length) {
            return plain.substring(0, length) + '…';
        }
        return plain;
    }

    function escapeHtml(text) {
        return $('<div>').text(text).html();
    }

    function buildRightOptionsHtml() {
        var html = '<option value="">Sin conexión</option>';
        getRowsContainer('right').find('.table-row').each(function () {
            var idx = $(this).attr('data-row-id');
            var content = $(this).find('.row-content-input').val();
            html += '<option value="' + idx + '">Elemento ' + idx + ': ' + escapeHtml(truncate(content, 40)) + '</option>';
        });
        return html;
    }

    function getAnswerKeyGroups() {
        return $answerKeyGroups.find('.answer-key-group');
    }

    function refreshAllAnswerKeySelects() {
        $answerKeyGroups.find('.answer-key-select').each(function () {
            var $select = $(this);
            var currentValue = $select.val();
            $select.html(buildRightOptionsHtml());
            $select.val(currentValue);
        });
    }

    function buildAnswerKeyRowHtml(leftIndex, previewContent) {
        return '<div class="answer-key-row" data-left-index="' + leftIndex + '">' +
            '<div class="answer-key-left">' +
                '<span class="answer-key-label">Elemento ' + leftIndex + ':</span>' +
                '<span class="answer-key-preview">' + escapeHtml(truncate(previewContent || '', 60)) + '</span>' +
            '</div>' +
            '<select class="answer-key-select">' + buildRightOptionsHtml() + '</select>' +
        '</div>';
    }

    function addAnswerKeyRowToAllGroups(leftIndex) {
        getAnswerKeyGroups().each(function () {
            $(this).find('.answer-key-rows').append(buildAnswerKeyRowHtml(leftIndex, ''));
        });
    }

    function removeAnswerKeyRowFromAllGroups(leftIndex) {
        getAnswerKeyGroups().each(function () {
            var $group = $(this);
            $group.find('.answer-key-row[data-left-index="' + leftIndex + '"]').remove();
            $group.find('.answer-key-row').each(function (index) {
                $(this).attr('data-left-index', index);
                $(this).find('.answer-key-label').text('Elemento ' + index + ':');
            });
        });
    }

    function adjustAnswerKeySelectsAfterRightRemoval(removedIndex) {
        $answerKeyGroups.find('.answer-key-select').each(function () {
            var $select = $(this);
            var currentValue = $select.val();
            var newValue = '';
            if (currentValue !== '') {
                var valueNum = parseInt(currentValue, 10);
                if (valueNum === removedIndex) {
                    newValue = '';
                } else if (valueNum > removedIndex) {
                    newValue = String(valueNum - 1);
                } else {
                    newValue = currentValue;
                }
            }
            $select.html(buildRightOptionsHtml());
            $select.val(newValue);
        });
    }

    function updateAnswerKeyLeftPreview(leftIndex, content) {
        $answerKeyGroups.find('.answer-key-row[data-left-index="' + leftIndex + '"] .answer-key-preview')
            .text(truncate(content, 60));
    }

    function renumberAnswerKeyGroups() {
        getAnswerKeyGroups().each(function (index) {
            $(this).find('.answer-key-group-title').text('Combinación ' + (index + 1));
        });
    }

    function updateRemoveGroupButtons() {
        var multipleGroups = getAnswerKeyGroups().length > 1;
        $answerKeyGroups.find('.remove-group-button').prop('disabled', !multipleGroups);
    }

    function addGroup() {
        var rowsHtml = '';
        getRowsContainer('left').find('.table-row').each(function () {
            var idx = $(this).attr('data-row-id');
            var content = $(this).find('.row-content-input').val();
            rowsHtml += buildAnswerKeyRowHtml(idx, content);
        });

        var groupHtml =
            '<div class="answer-key-group">' +
                '<div class="answer-key-group-header">' +
                    '<span class="answer-key-group-title"></span>' +
                    '<button type="button" class="remove-group-button">Eliminar combinación</button>' +
                '</div>' +
                '<div class="answer-key-rows">' + rowsHtml + '</div>' +
            '</div>';

        $answerKeyGroups.append(groupHtml);
        renumberAnswerKeyGroups();
        updateRemoveGroupButtons();
    }

    function removeGroup(event) {
        event.preventDefault();
        $(event.target).closest('.answer-key-group').remove();
        renumberAnswerKeyGroups();
        updateRemoveGroupButtons();
    }

    function addRow(event) {
        var side = $(event.target).data('side').toString();
        var $rows = getRowsContainer(side);
        var nextIndex = $rows.find('.table-row').length;

        var $row = $(
            '<div class="table-row" data-row-id="' + nextIndex + '">' +
                '<div class="row-content"><p>Elemento ' + nextIndex + ':</p></div>' +
                '<div class="row-content">' +
                    '<textarea class="row-content-input" placeholder="Contenido de la celda (HTML permitido)" name="content"></textarea>' +
                '</div>' +
                '<div class="row-actions"><button type="button" class="remove-row">Eliminar</button></div>' +
            '</div>'
        );

        $rows.append($row);

        if (side === 'left') {
            addAnswerKeyRowToAllGroups(nextIndex);
        } else {
            refreshAllAnswerKeySelects();
        }
    }

    function removeRow(event) {
        event.preventDefault();
        var $row = $(event.target).closest('.table-row');
        var side = $row.closest('.table-rows-container').data('side').toString();
        var removedIndex = parseInt($row.attr('data-row-id'), 10);

        $row.remove();
        renumberRows(side);

        if (side === 'left') {
            removeAnswerKeyRowFromAllGroups(removedIndex);
        } else {
            adjustAnswerKeySelectsAfterRightRemoval(removedIndex);
        }
    }

    function getItemsForSide(side) {
        var items = [];
        getRowsContainer(side).find('.row-content-input').each(function () {
            items.push($(this).val());
        });
        return items;
    }

    function getCorrectConnections() {
        var groups = [];
        getAnswerKeyGroups().each(function () {
            var group = {};
            $(this).find('.answer-key-row').each(function () {
                var leftIndex = $(this).attr('data-left-index');
                var value = $(this).find('.answer-key-select').val();
                if (value !== '') {
                    group[leftIndex] = parseInt(value, 10);
                }
            });
            groups.push(group);
        });
        return groups;
    }

    function getFormData() {
        return {
            display_name: $element.find('#display_name').val(),
            left_column_text: $element.find('#left_column_text').val(),
            right_column_text: $element.find('#right_column_text').val(),
            left_items: getItemsForSide('left'),
            right_items: getItemsForSide('right'),
            correct_connections: getCorrectConnections(),
            weight: $element.find('#weight').val(),
            max_attempts: $element.find('#max_attempts').val(),
            connect_color: $element.find('#connect_color').val(),
            correct_color: $element.find('#correct_color').val(),
            wrong_color: $element.find('#wrong_color').val(),
            corrected_color: $element.find('#corrected_color').val(),
            show_answer: $element.find('#show_answer').val()
        };
    }

    function showMessage(message, isError) {
        $errorMessage
            .text(message)
            .removeClass('success error')
            .addClass(isError ? 'error' : 'success');
    }

    function saveChanges(event) {
        if (event) {
            event.preventDefault();
        }

        var data = getFormData();
        var handlerUrl = runtime.handlerUrl(element, 'studio_submit');

        if ($.isFunction(runtime.notify)) {
            runtime.notify('save', { state: 'start' });
        }

        $.ajax({
            type: 'POST',
            url: handlerUrl,
            data: JSON.stringify(data),
            success: function (response) {
                if (response.result === 'success') {
                    if ($.isFunction(runtime.notify)) {
                        runtime.notify('save', { state: 'end' });
                    }
                } else {
                    showMessage(response.message || 'Error al guardar', true);
                }
            },
            error: function () {
                showMessage('Error al guardar los cambios', true);
            }
        });
    }

    // inicializar los selects de respuesta correcta con el valor guardado
    $answerKeyGroups.find('.answer-key-select').each(function () {
        var $select = $(this);
        var correctRight = $select.data('correct-right');
        $select.val(correctRight === '' || correctRight === undefined ? '' : String(correctRight));
    });
    renumberAnswerKeyGroups();
    updateRemoveGroupButtons();

    $element.find('.add-row-button').on('click', addRow);
    $element.on('click', '.remove-row', removeRow);

    $element.find('.add-group-button').on('click', addGroup);
    $answerKeyGroups.on('click', '.remove-group-button', removeGroup);

    $element.on('input', '.table-rows-container[data-side="left"] .row-content-input', function () {
        var leftIndex = $(this).closest('.table-row').attr('data-row-id');
        updateAnswerKeyLeftPreview(leftIndex, $(this).val());
    });

    $element.on('input', '.table-rows-container[data-side="right"] .row-content-input', function () {
        refreshAllAnswerKeySelects();
    });

    $saveButton.on('click', saveChanges);

    $cancelButton.on('click', function (event) {
        event.preventDefault();
        runtime.notify('cancel', {});
    });
}
