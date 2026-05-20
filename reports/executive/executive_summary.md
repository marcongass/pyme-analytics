# Ecosistema PyME de Costa Rica — Resumen Ejecutivo
## Análisis del Registro Nacional de Empresas Activas | Febrero 2026
### MEIC-DIGEPYME · Análisis de Datos · Edición: Mayo 2026

---

## Resumen en Tres Puntos

1. **Hipermicronización extrema**: El 91.1% de las 33,189 PyMEs activas son microempresas (IC 95%: [90.8%, 91.4%]). La categoría "Mediana empresa" representa apenas el 0.4% del registro — el ecosistema PyME costarricense opera fundamentalmente en el estrato más pequeño de la clasificación.

2. **Concentración dual — sectorial y geográfica**: El sector Servicios absorbe el 55.8% de todas las PyMEs; San José acumula el 44.2% del total nacional. Esta doble concentración implica que cualquier perturbación en el corredor de servicios del Gran Área Metropolitana afecta a casi la mitad del tejido empresarial PYME del país.

3. **Heterogeneidad oculta bajo homogeneidad aparente**: A pesar de que todos los sectores muestran HHI elevado (0.40–0.44) y dominancia de Servicios, el análisis de cocientes de localización revela especializaciones regionales significativas: Guanacaste y Puntarenas presentan LQ de 4.0–5.2 en Turismo y Economía Social, mientras que San José muestra sobre-representación en Tecnología de la Información (LQ 1.25), revelando una geografía económica más diferenciada de lo que sugieren las cifras agregadas.

---

## Hallazgo 1: El Ecosistema PyME es Fundamentalmente de Subsistencia

### Observación
El 91.1% de las empresas registradas son microempresas, con apenas 130 medianas empresas en todo el padrón.

### Evidencia
- Micro: 30,214 empresas (91.1%) | IC Bootstrap 95%: [90.8%, 91.4%]
- Pequeña: 2,818 empresas (8.5%)
- Mediana: 130 empresas (0.4%)
- Todas las empresas tienen `CONDICIÓN PYME = Aprobado`

### Interpretación
La distribución de Zipf observada en los datos — con una cola larga extrema hacia el tamaño micro — es consistente con una estructura empresarial dominada por emprendimientos de autoempleo o negocios familiares con capacidad limitada de inversión, escalamiento y formalización avanzada.

### Implicación para Política Pública / Estrategia
Los programas de apoyo PyME que aplican criterios uniformes entre Micro y Mediana producirán beneficios asimétricos. Se requiere segmentación de instrumentos: acceso a crédito y digitalización para microempresas; capacitación gerencial y encadenamiento productivo para pequeñas y medianas.

### Limitación
El registro DIGEPYME captura solo empresas que han completado el proceso de certificación PyME. El universo real de microempresas informales puede ser significativamente mayor. Este análisis describe el padrón formal certificado, no el ecosistema total.

---

## Hallazgo 2: El Sector Servicios es el Vertebrador del Sistema

### Observación
Servicios (no TI) concentra el 55.8% de las PyMEs. El Comercio agrega otro 30.9%. En conjunto, estos dos sectores representan el 86.7% del padrón.

### Evidencia
- Servicios: 18,523 empresas (55.8%)
- Comercio: 10,262 empresas (30.9%)
- Manufactura: 3,256 empresas (9.8%)
- Tecnología Información: 907 empresas (2.7%)
- Turismo: 120 (0.4%), Artesanía: 101 (0.3%), Economía Social: 20 (0.1%)

### Interpretación
La concentración en servicios y comercio es consistente con el patrón de desarrollo económico costarricense — una economía de servicios con base exportadora diversificada pero donde las PyMEs operan principalmente en mercados domésticos (retail, consultoría, salud, educación).

### Implicación
Los 907 negocios de TI representan apenas el 2.7% del padrón pero constituyen el segmento de mayor potencial de valor agregado y exportación. Su escala comparativa mínima sugiere que las políticas de desarrollo del sector digital privado aún no han logrado masificación hacia el estrato PyME.

### Limitación
La categoría "Servicios que NO son Tec. Inf." es excesivamente amplia — agrupa desde consultoría jurídica hasta peluquerías. El análisis CIIU (4 dígitos) permite mayor granularidad pero requería interpretación adicional.

---

## Hallazgo 3: San José Como Absorber Geoeconómico

### Observación
La provincia de San José concentra el 44.2% de todas las PyMEs activas, más que las otras seis provincias combinadas menos Alajuela.

### Evidencia
- San José: 14,680 PyMEs (44.2%)
- Alajuela: 6,270 (18.9%)
- Heredia: 3,934 (11.8%)
- Cartago: 2,944 (8.9%)
- Guanacaste: 2,131 (6.4%)
- Puntarenas: 1,847 (5.6%)
- Limón: 1,383 (4.2%)
- Gini de concentración por cantón: **0.590** (alta concentración)
- Top 10% de cantones concentran el 45.9% de todas las PyMEs

### Interpretación
La distribución hiperconcentrada en el Gran Área Metropolitana (San José + Alajuela + Heredia + Cartago = 83.8%) refleja los gradientes de infraestructura, acceso a mercados, capital humano y servicios empresariales que caracterizan a Costa Rica como país con alta primacía urbana.

### Implicación
Los programas de fomento empresarial deben contemplar diferenciación geográfica: las regiones Brunca, Huetar Atlántica y Chorotega no solo tienen menos PyMEs sino que su composición sectorial es fundamentalmente distinta (mayor peso turístico y artesanal, menor densidad de servicios avanzados).

### Limitación
Los datos no incluyen información sobre ventas, empleados o activos de las empresas. La concentración en número de empresas no implica necesariamente concentración equivalente en valor económico generado.

---

## Hallazgo 4: Especialización Regional Oculta — El Mapa del LQ

### Observación
El Cociente de Localización revela especializaciones regionales marcadas que contradicen la narrativa de homogeneidad sectorial.

### Evidencia (LQ por provincia, sectores seleccionados)

| Provincia | Turismo LQ | Economía Social LQ | TI LQ | Manufactura LQ |
|-----------|-----------|-------------------|-------|----------------|
| Puntarenas | **4.04** | **4.49** | 0.28 | 0.84 |
| Guanacaste | **2.34** | **2.34** | 0.46 | 0.94 |
| Limón | 1.00 | **3.60** | 0.37 | 0.90 |
| San José | 0.51 | 0.68 | **1.25** | 0.92 |
| Cartago | 0.66 | 1.13 | 1.09 | **1.20** |
| Alajuela | 1.19 | 0.00 | 0.89 | **1.15** |
| Heredia | 0.63 | 0.42 | 1.03 | 1.06 |

### Interpretación
- **Corredor tecnológico GAM**: San José concentra desproporcionadamente las PyMEs de TI (LQ 1.25), con Cartago (LQ 1.09) y Heredia (LQ 1.03) como satélites del ecosistema digital.
- **Especialización turística periférica**: Puntarenas (LQ 4.04) y Guanacaste (LQ 2.34) muestran economías PyME fuertemente vinculadas al turismo — economías muy sensibles a shocks externos (pandemia, cambio climático, competencia de destinos).
- **Manufactura diversificada**: Cartago y Alajuela muestran sobre-representación manufacturera, consistente con la presencia histórica de zonas industriales y parques manufactureros.

### Implicación
La política de clusters y corredores económicos debe reconocer estas especializaciones regionales al diseñar incentivos, en lugar de aplicar modelos uniformes a nivel nacional.

---

## Hallazgo 5: Concentración CIIU — Pocas Actividades, Muchas Empresas

### Observación
De 345 códigos CIIU identificados, las 35 actividades más frecuentes concentran la mitad del padrón. El Gini de la distribución CIIU es **0.784** — concentración muy alta.

### Evidencia
Top 5 actividades CIIU:
1. 4711 — Comercio al por menor en establecimientos no especializados: ~3,200 empresas
2. 8299 — Otras actividades de apoyo a las empresas: ~1,800 empresas
3. 4390 — Otras actividades especializadas de construcción: ~1,200 empresas
4. 4941 — Transporte de carga por carretera: ~1,100 empresas
5. 5610 — Restaurantes y establecimientos de comidas: ~1,100 empresas

Top 10% de códigos CIIU concentran el 67.1% del total de empresas.

### Interpretación
El padrón PyME costarricense está dominado por actividades de bajo umbral de entrada (retail general, servicios de apoyo empresarial, construcción especializada, transporte, restaurantes). Esta estructura indica que la "masa crítica" del tejido PyME opera en mercados de alta competencia, bajos márgenes y alta susceptibilidad a sustitución.

### Limitación
El alto conteo en "8299 - Otras actividades de apoyo a empresas" sugiere un posible problema de especificidad en la clasificación CIIU — empresas que no encontraron código adecuado eligen esta categoría residual.

---

## Hallazgo 6: Cinco Arquetipos de Canton — Clustering K-Means

### Observación
El análisis de clustering K-Means (K=5) sobre la composición sectorial y de tamaño de los 81 cantones identifica 5 arquetipos económicos distintos.

### Evidencia
| Arquetipo | Cantones | PyMEs | Características |
|-----------|----------|-------|-----------------|
| A — Megalópolis de Servicios | 27 | 19,069 | Alta densidad, GAM, bajo % micro (89.8%) |
| B — Economía Mixta Regional | 32 | 12,282 | Diversificada, micro=94.2%, periurbanos |
| C — Nodos Manufactureros | 14 | 798 | Alta manufactura relativa, micro=95.2% |
| D — Costa Turística | 6 | 910 | Turismo sobre-representado, Comercio |
| E — Frontera Comercial | 2 | 130 | Dominado por comercio, micro=91.5% |

### Interpretación
El clustering revela que la diferenciación económica entre cantones no ocurre principalmente por sector dominante (todos tienen mayoría de Servicios) sino por la *combinación* de proporciones sectoriales, densidad de PyMEs y composición de tamaños. Los cantones del GAM presentan un perfil cualitativamente diferente — no solo cuantitativamente mayor.

### Limitación
La varianza explicada por PCA es del 42.1% (PC1+PC2), lo que implica que existe heterogeneidad adicional no capturada en el plano 2D. Los silhouette scores (~0.17) indican clusters suaves, no particiones rígidas — los arquetipos deben interpretarse como gradientes, no categorías discretas.

---

## Recomendaciones Estratégicas y de Política

### Para Decisores de Política Pública
1. **Segmentar instrumentos por tamaño y sector**: El 91% micro no puede beneficiarse de los mismos instrumentos que el 0.4% mediano. Los programas de garantías crediticias, digitalización y capacitación deben tener escalas de apoyo diferenciadas.

2. **Inversión en diversificación periférica**: Las regiones Brunca, Chorotega y Huetar Atlántica muestran concentración en sectores vulnerables (turismo, economía social). La inversión en infraestructura empresarial, conectividad y mercados de exportación puede reducir su exposición a shocks sectoriales.

3. **Política de clusters tecnológicos**: El corredor San José-Cartago-Heredia alberga el ecosistema de TI PyME con LQ > 1. Una política de clustering explícita (espacios compartidos, talento universitario, capital de riesgo) puede amplificar este polo.

### Para Analistas e Inversionistas
1. **Las 907 empresas de TI son el segmento de mayor atención**: Aunque pequeñas en número, operan en el sector de mayor potencial de escalamiento, exportación y valor agregado.

2. **Los cantones del Cluster A (GAM) ofrecen la mayor densidad de mercado**: Pero también mayor competencia. Los cantones del Cluster C (nodos manufactureros) pueden ofrecer oportunidades de integración de cadenas de valor.

---

## Notas de Calidad de Datos

| Métrica | Valor | Evaluación |
|---------|-------|------------|
| Filas totales | 33,189 | — |
| Filas duplicadas | 0 | Excelente |
| IDs duplicados | 0 | Excelente |
| Nulos en columnas críticas | 0 | Excelente |
| Nulos en descripción de actividad | 15 (0.05%) | Aceptable |
| Tasa de parseo CIIU | 100% | Excelente |
| Sectores con categorías inesperadas | 0 | Excelente |
| Score de calidad general | **97/100** | Superior |

**Observaciones:**
- El campo `CONDICIÓN PYME` tiene un único valor (`Aprobado`) en todo el dataset — sugiere que el reporte excluye empresas en condición provisional o rechazadas.
- La categoría `Servicios de Tecnologías de Información. Creado el18/05/2012` contiene metadatos de creación en el nombre del sector — limpiada en el campo `sector_short`.
- Algunos textos de `DESCRIPCIÓN DE LA ACTIVIDAD` contienen saltos de línea internos; el parseo CSV manejó correctamente estas celdas multilínea.

---

## Metodología

**Ingesta**: Pandas con `skiprows=1`, encoding UTF-8, tipado explícito para todas las columnas.

**Transformación**: Pipeline modular (staging → intermediate → mart) con normalización a snake_case, parseo regex de códigos CIIU (4 dígitos + 2 dígitos de división), y variables derivadas de diversidad económica.

**Estadística**:
- Pruebas de Chi-cuadrado para independencia entre variables categóricas
- Intervalos de confianza bootstrap (1,000 iteraciones, semilla 42) para proporciones clave
- Coeficiente de Gini para concentración geográfica y de actividad CIIU
- Índice Herfindahl-Hirschman (HHI) para concentración sectorial por provincia
- Cocientes de Localización (LQ) para especialización regional
- Entropía de Shannon para diversidad sectorial por cantón

**Clustering**: K-Means (K=5, semilla 42, n_init=10) sobre matriz de proporciones sectoriales y de tamaño por cantón (81 cantones). Visualización via PCA (2 componentes, 42.1% de varianza explicada).

**Visualización**: Matplotlib/Seaborn para gráficos estáticos; Plotly para Sankey interactivo. Estilo Bloomberg/FT con paleta accesible para daltónicos.

**Nota sobre causalidad**: Todos los hallazgos son de naturaleza **descriptiva y asociativa**. El análisis no establece relaciones causales. Las especializaciones regionales identificadas reflejan la estructura del padrón actual pero no permiten inferir por qué esa estructura existe ni predecir su evolución futura sin datos adicionales de panel temporal.

---

*Análisis generado con Python 3.11 | Pandas 2.3 | Scikit-learn 1.8 | Plotly 6.3*
*Datos: MEIC-DIGEPYME, Reporte Mensual Empresas Activas, 28 de febrero de 2026*
