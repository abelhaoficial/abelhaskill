# Marca, logo, banner e apresentação

`ABELHA buscar "..." --em logo|papelaria|texto|slide|par|paleta` traz pontos de partida. O assunto do cliente decide.

## Se a marca já existe

Peça logo em vetor (SVG, PDF), cores e fontes. Tire as cores do arquivo, não do olho. Nunca redesenhe, estique, troque a cor ou ponha sombra na logo. Sem versão para fundo escuro, avise e proponha uma placa clara; não inverta por conta própria.

## Logo nova

1. Entenda: nome, o que vende, para quem, onde a logo mais aparece (fachada, uniforme, ícone de aplicativo) e três concorrentes para **não** parecer.
2. Liste dez objetos ou gestos do ramo. Risque os óbvios (engrenagem, globo, balão de conversa, folha). Fique com três.
3. Entregue três caminhos de verdade: só letra, símbolo com nome, emblema. Não três cores do mesmo.
4. Desenhe em SVG com formas simples e `viewBox`. Primeiro em preto; se depende de cor ou degradê, está fraca.
5. Teste olhando o print: 16 px, 48 px, 512 px, uma cor, negativo e ao lado das concorrentes.
6. Entregue: principal, horizontal, símbolo, uma cor, negativa, ícone de aplicativo (com margem de 20% para a máscara do Android) e favicon.

Não copie nem "adapte" marca existente. Avise que a busca de anterioridade no INPI é etapa do cliente antes de registrar.

## Guia em uma página

Logo e área livre · tamanho mínimo · cores com hex, uso e contraste · duas fontes com papéis · jeito de falar com três exemplos de certo e errado · foto: o que mostrar e evitar. Salve as cores com `ABELHA usar`, que gera `tokens.css` e `tokens.json`.

## Banner e rede social

Medidas mudam; confirme na plataforma antes de fechar. Ponto de partida em px: feed 1080×1350 · quadrado 1080×1080 · story e reel 1080×1920 (deixe livres cerca de 250 no topo e 340 embaixo) · capa do YouTube 2560×1440 (miolo seguro 1546×423) · miniatura 1280×720 · prévia de link 1200×630.

- Uma mensagem, um botão, até duas fontes. Legível no celular a um braço de distância.
- Faça em HTML no tamanho exato e capture com o Playwright. Texto continua texto, nunca dentro de imagem gerada.
- Impresso: 300 dpi, 3 mm de sangria, texto a 5 mm da borda, preto puro em letra pequena. A cor impressa difere da tela: peça prova.

## Apresentação

1. Uma frase: o que a pessoa deve decidir ao sair.
2. Roteiro só com os títulos. Lidos em sequência, eles já contam a história.
3. Um slide, uma ideia. Título diz a conclusão ("Entregas caíram 18% em março"), não o assunto ("Entregas").
4. Alterne denso e leve. Gráfico: `ABELHA buscar "faturamento por mês" --em grafico`.
5. Todo número com fonte e data. O que não foi confirmado fica marcado.
6. Capture cada slide e olhe: nada cortado, nada abaixo de 24 px em 1920×1080.
