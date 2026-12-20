# Ele é Exaltado — fundo para o Holyrics

| Arquivo | Uso |
|---|---|
| `ele-e-exaltado-animado.mp4` | Fundo animado, 1920×1080, 30 fps, 24 s em loop sem emenda |
| `ele-e-exaltado.png` | Versão estática, 1920×1080 |
| `previa-com-letra.png` | Prévia com uma estrofe de exemplo (não usar no telão) |

No Holyrics, deixe o vídeo em **repetir**. A cruz fica à direita: se a letra
encostar nela, use uma margem direita de ~25% ou fonte um pouco menor.

## Como foi feito

- Base: clipe de 4 s gerado no Google Flow (`fonte/flow-original.mp4`).
- Ampliado para 1920×1080, com correção de cor, brilho dourado no canto
  superior direito, sombra suave à esquerda/centro para a letra, vinheta,
  granulação leve e logo branco (60%) no canto inferior direito.
- Loop: o clipe é interpolado (câmera lenta) e percorrido para frente e para
  trás com curva suave, então o fim emenda exatamente no começo. O brilho
  dourado "respira" duas vezes por ciclo.

Scripts em `fonte/` (`logo.js` gera o PNG do logo, `camadas.py` as camadas,
`render.py` monta o MP4 a partir dos quadros interpolados `src.rgb`; veja o
comando do ffmpeg no topo de `render.py`).
