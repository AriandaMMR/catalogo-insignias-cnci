# Catálogo de insignias | CNCI

Sitio estático para publicar en Netlify. El repositorio puede ser público, pero solo deben incluirse imágenes y textos autorizados para difusión.

## Estructura

- `index.html`, `styles.css`, `app.js`: sitio público.
- `data/catalogo.json`: datos que consume la página (generados desde el Excel).
- `assets/insignias/`: imágenes PNG públicas.
- `descargas/`: ZIP por materia con las insignias disponibles.
- `admin/actualizar_catalogo.py`: actualizador del catálogo.
- `actualizar_catalogo.bat`: acceso rápido para Windows.

## Primera preparación

1. Conserva el Excel maestro en una ubicación privada, fuera de esta carpeta del proyecto.
2. Instala Python 3 en Windows si aún no está instalado.
3. Coloca las nuevas imágenes PNG en `assets/insignias/`. Respeta el nombre exacto registrado en la columna **Nombre exacto del archivo en Drive** del Excel.
4. Haz doble clic en `actualizar_catalogo.bat` y selecciona el Excel maestro cuando se abra la ventana.
5. El programa regenera `data/catalogo.json` y los ZIP de `descargas/`.
6. Revisa el catálogo localmente y después sube los cambios a GitHub.
7. Netlify detectará el commit y publicará la actualización.

También puedes ejecutar manualmente:

```bash
py -m pip install -r requirements.txt
py admin/actualizar_catalogo.py "C:\ruta\privada\catalogo_insignias_actualizado.xlsx"
```

## Añadir una materia

- Añade la materia en `Materias` con un ID nuevo (por ejemplo, `MAT-026`) y su estado.
- Añade sus tres filas en `Insignias`, usando los tipos `Actividad 1`, `Actividad 2` y `Proyecto modular e integrador`.
- El nombre de archivo debe coincidir exactamente con el PNG que se coloque en `assets/insignias/`.
- Ejecuta el actualizador. Si aún no existe una imagen, aparecerá como pendiente; si la materia está marcada `En elaboración`, la página mostrará ese estado.

## GitHub público y privacidad

**No guardes el Excel maestro en este repositorio.** El `.gitignore` excluye hojas de cálculo como protección adicional, pero revisa siempre los archivos antes de hacer commit. Todo lo que subas al repositorio público —incluidas las imágenes, los textos, el historial y los ZIP— podrá ser visto y descargado por cualquiera.

## Publicar en Netlify

Conecta el repositorio de GitHub a Netlify y configura el directorio de publicación como la raíz del proyecto (`.`). No se requiere comando de build. Cada push a la rama conectada genera un nuevo despliegue.

## Estado actual

- 25 materias registradas.
- 72 insignias con imagen.
- I-25 está marcada como `En elaboración` y sus imágenes aún no están disponibles.
