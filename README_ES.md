# CMM Connect with Line XBlock

![coverage](coverage-badge.svg)

[Read on english](README.md)

CMM Connect with Line XBlock es una herramienta educativa diseñada para integrarse en [cursos de edX](https://www.edx.org/). Permite a los estudiantes realizar la clásica actividad de emparejamiento: conectar elementos relacionados entre dos columnas trazando una línea entre ellos, lo cual es útil para evaluar su comprensión de relaciones, definiciones, causas/efectos o cualquier par de conceptos relacionados.

Actualmente este XBlock solo está disponible en español.

![Ejemplo de uso de CMM Connect with Line XBlock](connectwithline/static/images/example.png)

## Instalación

El método de instalación de CMM Connect with Line XBlock puede variar según tu configuración de Open edX. Se recomienda consultar la [documentación oficial](https://edx.readthedocs.io/projects/edx-installing-configuring-and-running/en/latest/configuration/install_xblock.html) para obtener orientación detallada.

Para activar CMM Connect with Line XBlock en un curso, debe agregarse a la lista de módulos avanzados. Esto se puede hacer en la configuración avanzada del curso ingresando `connectwithline` como nombre del módulo.

## Cómo usar

- Crea los elementos de la columna izquierda y derecha en Studio (cada columna puede tener una cantidad distinta de elementos, y el contenido acepta HTML)
- Define una o más combinaciones correctas válidas, asociando cada elemento de la izquierda con el de la derecha con el que debe conectarse
- Los estudiantes hacen clic en un elemento de cada lado para trazar una línea de conexión; al hacer clic nuevamente sobre un elemento conectado pueden rehacer la conexión
- Los estudiantes envían su respuesta para calificarla y pueden reintentar hasta agotar sus intentos (si se definió un límite)

### Configuración del contenido

El CMM Connect with Line XBlock permite configurar:

- **Display Name**: El título del módulo que ven los estudiantes
- **Título de columna izquierda/derecha**: Texto que se muestra sobre cada columna (acepta HTML)
- **Elementos de columna izquierda/derecha**: Los elementos a conectar en cada lado (aceptan HTML, cantidad independiente por columna)
- **Conexiones correctas**: Una o más combinaciones válidas de izquierda a derecha; al estudiante le basta con acertar una de ellas
- **Colores**: Colores independientes para una conexión activa, una conexión correcta, una conexión incorrecta y la superposición de la respuesta revelada
- **Peso**: El peso del problema para la calificación
- **Número de intentos**: Cuántas veces puede el estudiante enviar una respuesta (0 para intentos ilimitados)
- **Mostrar respuesta**: Si los estudiantes pueden revelar una combinación correcta una vez agotados sus intentos

![Configuración del XBlock](connectwithline/static/images/example-studio.png)

## Casos de uso

- Emparejar términos con sus definiciones
- Conectar causas con sus efectos
- Asociar países con sus capitales
- Relacionar fórmulas con sus nombres o usos
- Cualquier ejercicio de relación entre dos columnas

## Puntuación

El CMM Connect with Line XBlock asigna puntuaciones basadas en:
- Crédito completo cuando las conexiones del estudiante coinciden exactamente con alguna de las combinaciones correctas configuradas
- Sin crédito en caso contrario, mostrando retroalimentación por cada conexión (correcta/incorrecta) después de cada intento

## Licencia

Este proyecto está licenciado bajo la Licencia MIT. Ver [LICENSE](LICENSE).

## Soporte

Para reportar problemas o solicitar nuevas funciones, por favor crea un issue en el repositorio del proyecto.
