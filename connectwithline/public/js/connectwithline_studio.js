/* JS for ConnectWithLineXBlock studio view */
function ConnectWithLineXBlockStudio(runtime, element) {
    'use strict';

    var $element = $(element);
    var $saveButton = $element.find('.save-button');
    var $cancelButton = $element.find('.cancel-button');
    var $errorMessage = $element.find('.xblock-editor-error-message');

    function getFormData() {
        return {
            display_name: $element.find('#display_name').val(),
            left_column_text: $element.find('#left_column_text').val(),
            right_column_text: $element.find('#right_column_text').val()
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

    $saveButton.on('click', saveChanges);

    $cancelButton.on('click', function (event) {
        event.preventDefault();
        runtime.notify('cancel', {});
    });
}
