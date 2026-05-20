# LinkedIn Publication — Costa Rica PyME Ecosystem Analytics

## Orden de Imágenes para el Carrusel

Sube estos archivos como **un solo PDF** en LinkedIn (usa "Documento", no "Imagen").
Orden exacto:

| # | Archivo | Qué muestra |
|---|---------|-------------|
| 1 | `01_cover.png` | Portada – 33,189 empresas analizadas |
| 2 | `02_context.png` | ¿Qué analizamos? Dataset + técnicas |
| 3 | `03_tamano.png` | Hallazgo 1 – 91.1% son Microempresas |
| 4 | `04_provinces.png` | Hallazgo 2 – San José = 44.2% del país |
| 5 | `05_lq.png` | Hallazgo 3 – Especialización regional oculta (LQ) |
| 6 | `06_heatmap.png` | Hallazgo 4 – Composición sectorial por provincia |
| 7 | `07_ciiu.png` | Hallazgo 5 – Gini CIIU = 0.784 (concentración actividades) |
| 8 | `08_clusters.png` | Hallazgo 6 – 5 arquetipos económicos (K-Means) |
| 9 | `09_architecture.png` | Arquitectura del proyecto / Stack técnico |
| 10 | `10_cta.png` | CTA – GitHub + hashtags |

---

## Instrucciones para crear el PDF

1. Abre Canva (canva.com) → "Crear diseño" → "Presentación" → 1:1 ratio
2. Importa los 10 PNG en orden
3. Exporta como PDF de alta calidad (sin compresión)
4. En LinkedIn: "Crear post" → ícono de documento (📄) → sube el PDF

---

## Texto del Post

Copia este texto exactamente en el campo de LinkedIn. Los primeros dos renglones
son los únicos visibles antes del "ver más" — son los más críticos.

---

Solo 130 empresas medianas en todo Costa Rica.
33,189 analizadas. Aquí está el mapa real del ecosistema PyME.

Construí un pipeline de analytics completo sobre el registro oficial del MEIC (datos abiertos) y encontré 6 hallazgos que deberían cambiar cómo diseñamos política para PyMEs.

Aquí van 👇

━━━━━━━━━━━━━━━━━━━

① El ecosistema PyME es de subsistencia, no de crecimiento

91.1% son microempresas. Solo 130 medianas en todo el padrón.
IC Bootstrap 95%: [90.8%, 91.4%] — no es margen de error, es certeza estadística.

━━━━━━━━━━━━━━━━━━━

② San José absorbe casi la mitad del país

44.2% de todas las PyMEs activas están en San José.
GAM (SJ + Alajuela + Heredia + Cartago) = 83.8% del total.
Gini de concentración cantonal: 0.590 — alta concentración.

Una sola perturbación en el corredor capitalino afecta a la mitad del tejido empresarial formal del país.

━━━━━━━━━━━━━━━━━━━

③ Las regiones costeras están hiperespecializadas (y expuestas)

Calculé el Cociente de Localización (LQ) por provincia y sector:

→ Puntarenas: LQ = 4.04 en Turismo
→ Guanacaste: LQ = 2.34 en Turismo
→ Limón: LQ = 3.60 en Economía Social
→ San José: LQ = 1.25 en Tecnología de la Información

Economías locales con exposición extrema a shocks externos.

━━━━━━━━━━━━━━━━━━━

④ La concentración sectorial es altísima

Servicios absorbe el 55.8% nacional.
Servicios + Comercio = 86.7% del padrón.

HHI por provincia: 0.40–0.44 (alta concentración en todos los territorios).

━━━━━━━━━━━━━━━━━━━

⑤ Pocas actividades, muchas empresas

Gini CIIU = 0.784.
Top 10% de los 345 códigos de actividad = 67.1% de las empresas.

Retail general, servicios de apoyo, construcción, transporte y restaurantes dominan.
Bajo umbral de entrada. Márgenes comprimidos. Alta sustitución.

━━━━━━━━━━━━━━━━━━━

⑥ No existe "la PyME costarricense" — existen 5 arquetipos

K-Means clustering sobre el perfil sectorial de los 81 cantones identificó:

→ Megalópolis de Servicios — GAM, 19,069 PyMEs
→ Economía Mixta Regional — periurbano diversificado
→ Nodos Manufactureros — alta manufactura relativa
→ Costa Turística — Puntarenas, Guanacaste
→ Frontera Comercial — comercio dominante

La política uniforme es ineficiente por definición.

━━━━━━━━━━━━━━━━━━━

Stack técnico:
Python · Pandas · Scikit-learn · Plotly · Seaborn
Chi-square + Cramér's V · Bootstrap CI · HHI · LQ · Entropía de Shannon · K-Means · PCA

Todo el código está en GitHub (link en primer comentario).

¿Cuál hallazgo te sorprendió más?

#DataScience #Analytics #Python #CostaRica #DataEngineering #OpenData #PyME #LATAM #PortfolioProject #MachineLearning

---

## Primer Comentario (publicar inmediatamente después)

> Link al repositorio: github.com/marcongass/pyme-analytics
>
> Dataset fuente: datos.go.cr · MEIC-DIGEPYME · Reporte Mensual Empresas Activas

---

## Estrategia de Publicación

**Cuándo publicar:**
- Martes, miércoles o jueves
- Entre 7:30 AM y 9:30 AM (hora Costa Rica / hora local)

**Las primeras 2 horas son decisivas:**
1. Responde TODOS los comentarios — especialmente los primeros 5
2. Pide a 3-5 contactos que comenten (no solo den like) antes o justo después de publicar
3. No edites el post después de publicado — el algoritmo penaliza ediciones tempranas
4. Publica el comentario con el link de GitHub dentro de los primeros 60 segundos

**Hashtags:** Incluye exactamente los del post — ni más ni menos.
Los primeros 3 (#DataScience #Analytics #Python) tienen el mayor volumen en LATAM.

---

## Nota sobre el Formato PDF

El carrusel en formato PDF tiene 3-5x más alcance orgánico que una imagen individual en LinkedIn.
LinkedIn lo convierte automáticamente en carrusel deslizable.
Asegúrate de que el PDF mantenga los colores oscuros — algunos exportadores los aclaran.
Usa Canva Pro o Adobe para máxima fidelidad de color.
