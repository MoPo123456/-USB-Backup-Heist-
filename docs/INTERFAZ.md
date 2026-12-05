# USB Backup Heist — Diseño de interfaz

## Dirección visual

La interfaz toma como referencia de organización el documento visual **RescueCopy Desktop** aportado por el usuario. No se copiará su identidad ni se convertirá el producto en una herramienta de recuperación de discos: se adaptará su estructura al propósito de USB Backup Heist.

La identidad propia combinará:
- Tema oscuro, tecnológico y legible.
- Acentos verde neón y blanco, coordinados con la marca NoderCode.
- Ilustraciones originales de temática cómica: un ladrón caricaturesco escapando con archivos y un policía caricaturesco persiguiéndolo.
- La persecución será un recurso visual decorativo; nunca debe ocultar estados, errores, advertencias o controles.
- Iconografía clara para discos, carpetas, transferencia, verificación y reportes.

## Marca y apertura

Al iniciar el programa se mostrará una pantalla de bienvenida:
1. Logo oficial de **NoderCode**, usando el archivo original proporcionado por el usuario sin redibujarlo ni alterar sus proporciones o colores.
2. Nombre del producto: **USB Backup Heist**.
3. Leyenda exacta: **Powered by NoderCode**.
4. Transición breve y suave hacia el panel principal.

El logo se usará también de forma discreta en el área de marca del panel principal y en el pie de los informes, sin competir con el nombre del producto.

## Estructura de navegación

Se adopta la organización lateral del PDF de referencia, adaptada a las funciones reales del proyecto:

- Inicio
- Origen
- Explorador
- Destino
- Respaldo
- Informes
- Configuración

## Pantallas

### 1. Inicio
- Resumen de unidades externas detectadas.
- Estado del sistema y espacio disponible.
- Acceso destacado a crear un respaldo.
- Ilustración principal del ladrón y el policía.
- Avisos claros cuando no se detecta una unidad externa.

### 2. Origen
- Carpetas del usuario actual disponibles para respaldar: Documentos, Escritorio, Imágenes, Vídeos y Descargas.
- Opción para agregar manualmente una carpeta autorizada.
- Tamaño estimado y cantidad de archivos.
- Selección explícita de carpetas; no se inspeccionarán perfiles de otras personas.

### 3. Explorador
- Vista en árbol de las carpetas seleccionadas.
- Nombre, tipo, tamaño y fecha de modificación.
- Búsqueda por nombre, insensible a mayúsculas y minúsculas.
- Pestaña independiente para cada carpeta de origen.
- Permite excluir explícitamente el archivo o carpeta seleccionados.
- Las exclusiones se aplican tanto al análisis del tamaño como a la copia y al informe.
- Las carpetas excluidas se omiten durante el recorrido, no solo al contabilizar archivos.
- La búsqueda sigue siendo solo un filtro visual; no modifica las exclusiones.
- No se mostrarán archivos de otras cuentas ni contenido al que el usuario no tenga acceso.

### 4. Destino
- Unidades externas detectadas y opción de elegir una ruta manual.
- Capacidad total, espacio libre y espacio estimado requerido.
- Advertencia visible si el destino no parece ser una unidad externa.
- Bloqueo de destinos que estén dentro del árbol de origen o puedan provocar una copia recursiva.

### 5. Respaldo
- Resumen de origen y destino antes de comenzar.
- Confirmación explícita del usuario.
- Progreso general y por archivo.
- Velocidad y cantidad transferida cuando esos datos estén disponibles.
- Estado de verificación SHA-256.
- Controles para pausar o cancelar solo cuando el motor pueda garantizar ese comportamiento.
- Ilustración animada opcional de la persecución, siempre secundaria al progreso real.

### 6. Informes
- Resultado: completado, completado con advertencias o fallido.
- Archivos copiados, omitidos y con errores.
- Verificación de integridad.
- Fecha, duración y ubicación del informe.
- Exportación del reporte a un formato legible.

### 7. Configuración
- Preferencias visuales y de comportamiento.
- Idioma, si se incorpora soporte multilingüe.
- Ubicación de informes.
- Opciones de exclusión de archivos y carpetas.
- Información de versión y créditos NoderCode.

## Principios de seguridad y experiencia

- Operación visible, local y con consentimiento explícito.
- No se enviarán archivos ni metadatos a Internet.
- No habrá copia oculta, ejecución automática de respaldos ni elevación de privilegios.
- Nunca se sobrescribirán archivos existentes sin una política explícita y una confirmación futura.
- Las advertencias técnicas tendrán prioridad sobre los elementos humorísticos.
- Los estados visuales reflejarán datos reales del motor; no se mostrarán porcentajes ni tiempos inventados.

## Relación con el PDF de referencia

Se reutiliza como guía de organización la secuencia de pantallas del PDF: Inicio, selección de origen, escaneo/seguimiento, explorador, destino, copia, informes y configuración. Los conceptos propios de recuperación de discos —SMART, sectores dañados, clonación de discos y probabilidades de recuperación— no forman parte de USB Backup Heist y no se mostrarán como funciones disponibles.

## Estado

Este documento fija la dirección visual y la arquitectura funcional de pantallas. La base gráfica está implementada con PySide6 como dependencia opcional: navegación, selección de origen, análisis asíncrono, selección de destino, confirmación explícita, ejecución en segundo plano y progreso. El logo original de NoderCode está integrado como recurso empaquetado sin modificar su imagen. La consola se conserva como alternativa independiente. La pantalla de bienvenida incluye fundido de entrada y salida, logo, nombre del producto y leyenda de marca. La selección de origen carga inicialmente las carpetas comunes disponibles del usuario y descarta el análisis anterior cuando la selección cambia. Los avisos del análisis se presentan en pantalla. El Explorador ofrece pestañas por carpeta, árbol de archivos, columnas de nombre/tamaño/tipo/fecha y búsqueda recursiva por nombre. Ya permite excluir archivos y carpetas seleccionados; esas exclusiones se propagan al análisis y al motor de copia, y se registran en el informe. Las carpetas excluidas se podan del recorrido. La persistencia local ya guarda carpetas de origen, destino, exclusiones y estado de ventana; también ofrece restablecimiento de preferencias sin tocar respaldos. Quedan pendientes tema claro, ilustración animada de la persecución y validación local en Windows, macOS y Linux.
