# Ivania Workshop · IW-C001 R002

Biblioteca editorial estática. Este paquete contiene una página principal y una calculadora de precios, descuentos, punto de equilibrio y tarifa por hora. No requiere backend ni dependencias externas en ejecución.

## Reproducción local

- Abrir `index.html` con un navegador que permita navegación local. Si el navegador restringe archivos locales, servir la carpeta con un servidor estático autorizado.
- Motor: `node tests/pricing.test.cjs` (Node.js 22 utilizado en la prueba).
- Navegador: `python tests/browser_smoke.py` (requiere Playwright y Chromium instalados; `CHROMIUM_PATH` puede seleccionar el ejecutable). La prueba carga el HTML en memoria, no comprueba HTTPS público.
- Resultados observados: `evidencia/precios/node-results.txt` y `evidencia/precios/browser-results.json`.

## Modelo matemático

Con precio P, unidades Q, costo variable unitario C y costos fijos F:

- Ingreso = P × Q.
- Contribución = (P − C) × Q.
- Utilidad operativa = (P − C) × Q − F.
- Punto de equilibrio para unidades enteras = techo(F / (P − C)), si P > C.
- Volumen para conservar la utilidad original = contribución inicial / nueva contribución unitaria, si esta es positiva y la inicial no es negativa.
- Tarifa modelada = (remuneración + gastos) / (1 − reserva) / horas facturables.

R002 realiza aritmética racional con BigInt y obtiene los techos de unidades sin redondeo binario. Los resultados numéricos de visualización y exportación son aproximaciones en JavaScript Number; `inputDecimals` conserva las entradas decimales exactas como texto. Se rechazan resultados fuera del rango admitido y umbrales enteros superiores al entero seguro de JavaScript. Los escenarios no predicen la demanda. La reserva no es una tasa fiscal oficial.

## Regresión corregida

R001: P=1.2, C=1, F=0.6 mostraba 4 unidades por representación binaria; R002 obtiene exactamente 3. Un exceso real de F=0.6000000000001 sigue exigiendo 4. El archivo R001 original se conserva fuera de esta versión; no se sobrescribe su historia.

## Integración propuesta

Repositorio objetivo: `ivaniaworkshop-commits/ivania-workshop-tools`.
Rama candidata propuesta: `editorial/iw-c001-r002`.

1. Verificar autorización efectiva de escritura del conector; consultar estado y base actuales de `main`.
2. Crear rama candidata. Integrar rutas nuevas sin sobrescribir README ni archivos existentes. Comprobar readback y hashes.
3. Revisar el PR. El flujo `verify.yml` es una propuesta de GitHub Actions sin despliegue; no se ha ejecutado en GitHub. Su activación debe respetar autorización y cuotas.
4. Tras revisión y autorización de publicación, fusionar el PR y habilitar Pages desde `main` / `root` mediante una cuenta autorizada (o configurar una vía de despliegue aprobada).
5. Comprobar acceso HTTPS, navegación desde la portada a la calculadora, consola, escenarios, exportaciones y responsive en un navegador real.

No hay URL pública acreditada; no se ha efectuado despliegue ni fusión. Los resultados del paquete son locales.
