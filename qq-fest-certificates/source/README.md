# QQ FEST сертификаттары: бастапқы файлдар

1. Ою-өрнек ресурстары: `node orn_svg.js && node orn_png.js && node flagtex.js` (нәтижесі `r/` бумасына жазылады).
2. Blender (bpy 5.3, Cycles) арқылы 3D фон: `python blender/scene.py -- 1 r/full_1.png 64 100` (2 және 3 орын үшін де осылай).
   HDRI: Poly Haven `studio_small_09_2k.hdr` (CC0), `hdri/studio.hdr` жолына қойылады.
3. Мәтін қабаты және PNG/PDF экспорты: `node render5.js r/full_ <шығыс_бумасы>`.

Шрифттер: Montserrat, Cormorant Garamond (@fontsource, OFL). Ту: Wikimedia Commons-тағы ресми SVG (public domain).
