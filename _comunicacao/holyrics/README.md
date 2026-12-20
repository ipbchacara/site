# Fundo Holyrics · Dízimos e Ofertas

Fundo de telão (1920×1080, 16:9) para exibir a letra das músicas durante o momento de dízimos e ofertas, com QR code para https://ipchacara.org/pix/.

| Arquivo | Uso |
|---|---|
| `fundo-dizimo-oferta-animado.mp4` | Fundo em vídeo, loop de 20 s sem emenda (luzes em movimento lento, partículas douradas, brilho no título). |
| `fundo-dizimo-oferta.png` | Versão estática. |
| `fundo-dizimo-oferta.html` | Fonte. Abra com `#animar` no fim do endereço para ver a animação no navegador. |
| `qr-pix.svg` | QR code isolado. |

## No Holyrics

1. Importe o MP4 (ou o PNG) como fundo e marque para repetir (loop).
2. A coluna da direita (520 px, ~27% da largura) é reservada para o QR code: nas configurações de texto, coloque margem direita de ~28% para a letra não cobrir o QR.
3. Use letra branca; o fundo já é escuro o bastante para não precisar de sombra forte.

## Músicas prontas

- `ele-e-exaltado/`: slides 00–10 em PNG, na ordem em que a música é cantada (00 é o título), com a letra já aplicada sobre o fundo. Também traz `letra-holyrics.txt` (estrofes separadas por linha em branco) para colar no Holyrics e usar com o fundo em vídeo. `gerar-slides.js` regera os PNGs (Node + Playwright).
