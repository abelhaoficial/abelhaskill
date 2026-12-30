# Movimento, 3D e GIF

Um momento forte por página. O resto só responde ao toque.

## Escolher a técnica mais leve que resolve

| Quero | Use |
|---|---|
| Resposta de botão, menu, painel | CSS `transition`, 150 a 300ms |
| Entrada ou efeito ligado à rolagem | CSS `animation-timeline: view()` dentro de `@supports` |
| Elemento que vira outro, troca de página | View Transitions, com troca direta como reserva |
| Sequência complexa com rolagem | GSAP + ScrollTrigger |
| Camadas com profundidade | CSS `perspective` e `translateZ` |
| Produto ou lugar em 3D | Three.js com `assets/cena3d.js` |
| Desenho animado leve | SVG, Lottie ou sprite com `steps()` |
| Trecho curto em laço | Vídeo mudo WebM e MP4, com `poster` |

Consulte a licença antes de usar biblioteca em produto vendido.

## Regras

- Anime `transform`, `opacity`, `clip-path`. Nunca `transition: all`, largura, altura, `top` ou `left`.
- Saída mais rápida que entrada. Curva própria do projeto em token.
- Não sequestre a rolagem. Voltar, teclado e toque continuam normais.
- `prefers-reduced-motion`: vá direto ao resultado final.
- O conteúdo existe no HTML. Animação que falha não pode esconder texto.
- Movimento automático acima de 5 segundos precisa de pausa. Nada pisca mais de 3 vezes por segundo.

## 3D

Copie `assets/cena3d.js` para o projeto em vez de escrever do zero. Ele já carrega sob demanda, mantém a imagem se o 3D falhar, enquadra o modelo, só desenha quando algo muda, respeita movimento reduzido e limpa a memória.

- Sem empacotador, declare `three` e `three/addons/` em um `importmap` com versão fixa e igual nos dois.
- Uma cena por página. Modelo GLB comprimido; meta de até 2 MB e 100 mil triângulos.
- O objeto 3D precisa ser do assunto. Esfera, cubo ou bolha flutuando sem motivo é cara de IA.
- Sem modelo do cliente, construa com formas simples bem iluminadas ou use modelo com licença livre, com crédito.
- Teste em celular comum. Se engasgar, reduza textura e sombra antes de reduzir a ideia.

## GIF

No site, vídeo mudo em laço ou WebP animado pesa muito menos. GIF de verdade só para e-mail, WhatsApp ou quando pedirem:

`ffmpeg -i entrada.mp4 -vf "fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" saida.gif`

Até 5 segundos, 480px e 3 MB.
