# Batuta virtual

Prueba de concepto simple para controlar multimedia de Windows con una mano, OpenCV y MediaPipe. Todo se procesa localmente y no se guardan imágenes.

## Preparación

Requiere Windows 10/11, Python 3.10 o 3.11 y una cámara.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

El modelo oficial ya está en `models/gesture_recognizer.task`. Su fuente es:
`https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task`.

Primero se recomienda probar sin modificar Windows:

```powershell
python main.py --simulate
```

Para controlar volumen y reproducción realmente:

```powershell
python main.py
```

Cerrar con `Esc` o `Q`.

## Gestos

- Puño durante 0,5 s: reproducir/pausar.
- Palma abierta durante 0,8 s: silenciar/restaurar.
- Índice y medio hacia arriba o abajo: volumen ±5%.
- Opcional, después de validar lo anterior: `--enable-tracks` habilita barridos del índice para pista anterior/siguiente.

La mano debe permanecer dentro del rectángulo verde. Dos manos, baja confianza, movimientos cortos o diagonales no ejecutan acciones. Los valores fáciles de ajustar están juntos al inicio de `gesture.py`.

## Comprobación breve

1. Ejecutar primero con `--simulate` y confirmar que se ven los 21 puntos.
2. Probar 10 veces cada gesto principal con luz normal; el objetivo es al menos 8 aciertos.
3. Mantener puño y palma: cada pose debe actuar una sola vez.
4. Probar ambas manos, salir de la zona, hacer diagonales y mostrar dos manos: no debe actuar.
5. Repetir sin `--simulate` con un reproductor abierto y confirmar volumen, silencio y reproducción.

Las pruebas automáticas cubren solamente la lógica determinista:

```powershell
python -m unittest tests.test_gesture -v
```
