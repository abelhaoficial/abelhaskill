# Jogos 3D

Onde a IA mais erra: o código parece certo, mas na tela não funciona. Por isso a regra é **jogar cada passo antes do próximo**.

## Escolher o motor

| Objetivo | Use |
|---|---|
| Jogar no link, propaganda, jogo leve | Three.js + Rapier |
| Jogo próprio para Android, iOS e PC | Godot 4: cenas em texto, que dá para ler e conferir |
| Projeto já em Unity, ou equipe que domina | Unity |
| Visual realista de console ou PC | Unreal; boa parte é visual e o usuário monta no editor |
| Público do Roblox | Roblox Studio com Luau |

Confira a versão instalada antes de escrever: Godot 3 e 4 têm nomes diferentes, e Unity muda sistema de entrada e física entre versões.

## Antes do código

Combine em cinco linhas: o que o jogador faz a cada segundo · o que ele quer · o que atrapalha · como perde e recomeça · onde roda. Depois, limite a primeira entrega a **uma fase completa**: começar, jogar, ganhar, perder, recomeçar.

Jogo grande, online ou mundo aberto: diga que o caminho é protótipo primeiro. Não prometa jogo de estúdio em um pedido.

## Ordem

1. Caixa cinza: personagem, chão, câmera, uma colisão. Jogue e fotografe.
2. Regra completa da fase, ainda sem arte.
3. Sensação: resposta, som, impacto.
4. Arte, luz e interface.
5. Mais fases, só depois que uma ficou boa.

## Dificuldades conhecidas e a saída

| Problema | Saída |
|---|---|
| Velocidade muda conforme o aparelho | Passo fixo de física e desenho interpolado; `assets/jogo-nucleo.js` já faz |
| Atravessa parede | Colisão contínua no que é rápido, formas simples no lugar da malha, nunca teleportar corpo físico |
| Treme ou escorrega | Um só dono da posição: a física **ou** o código. Personagem com controlador cinemático |
| Controle "duro" | Aceleração curta; tolerância de 100ms para pular após a borda; guardar o aperto por 100ms; gravidade maior na descida. Números em um arquivo só, ajustados jogando |
| Câmera entra na parede ou enjoa | Raio da câmera ao personagem, suavização por tempo, tremor desligável |
| Personagem some da tela no celular em pé | Enquadre pela largura e pela altura; fotografe em 390x844 e 844x390, não só no computador |
| Modelo gigante, deitado ou de costas | Ao importar, meça a caixa, padronize em metros, fotografe de frente e de lado, liste as animações pelo nome |
| Cena bonita que trava | Orçamento abaixo; instâncias para repetidos, sombra em uma luz, texturas comprimidas |
| Engasga de tempos em tempos | Não criar objeto por quadro; reserva para tiros e partículas |
| Tudo com arte diferente | Um guia de estilo: paleta, escala, densidade de textura, tipo de luz |
| Código vira bolo e a IA se perde | Regra separada do desenho, arquivos por sistema, `.abelha/jogo.md` com decisões em até 30 linhas |
| IA inventa caminho de nó ou cena | Leia a cena real antes de citar; abra o projeto pela linha de comando e leia os erros |
| Bug que não se repete | Sorteio com semente e gravação das entradas |
| Toque ruim no celular | Botões de 64px ou mais, longe das bordas, vários dedos, sem depender de cor |

## Orçamento inicial para celular comum

60 quadros por segundo com 30 como piso · até 100 chamadas de desenho · 100 a 200 mil triângulos na tela · texturas de 1024 · primeira carga web de até 10 MB. É ponto de partida: meça no aparelho mais fraco que o jogo precisa atender.

## Web

Copie `assets/jogo-nucleo.js`: laço fixo, teclado e toque, sorteio, reserva de objetos e progresso salvo. Teste a regra pelo Node chamando `laco.avancar()`, sem abrir tela. Som só começa depois do primeiro toque. Trate a perda de contexto do WebGL e a rotação da tela.

Só em desenvolvimento, exponha a leitura do estado (`window.__jogo = { get placar() {…} }`) e teste com `segurar`, `verdade`, `foto` e `fps`. Mova pelo teclado de verdade; não altere o estado para o teste passar. O FPS medido no computador ou sem placa de vídeo não vale como FPS do celular.

## Godot, Unity e Unreal

- **Godot 4:** `godot --headless --path . --import` e depois `--quit-after 120` revelam erros de script e cena. `_physics_process` para mover, `_process` para desenhar, sinais entre cenas.
- **Unity:** compile e teste com `-batchmode -runTests -logFile -`; leia o log. Entrada em `Update`, física em `FixedUpdate`. Não edite `.unity` ou `.prefab` à mão sem necessidade; prefira script de editor e versione os `.meta`.
- **Unreal:** C++ para a base e valores expostos para o editor. Avise que Blueprint precisa ser montado pelo usuário.

Diga sempre o que precisa ser clicado no editor, passo a passo.

## Online, dinheiro e conteúdo

- Servidor decide posição, dano, placar e moeda. O celular do jogador mente.
- Comece por placar ou turno; tempo real é outro projeto.
- Não use personagem, música, marca nem modelo sem licença. Guarde origem e licença em `CREDITOS.md`.
- Caixa surpresa paga e público infantil têm regras próprias nas lojas e na lei: avise antes de criar.
