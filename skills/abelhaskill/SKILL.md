---
name: abelhaskill
description: Use para criar, alterar, corrigir, testar, redesenhar ou proteger sistemas, sites, painéis, APIs, aplicativos Android e iOS, jogos 3D e bancos de dados. Cobre backend, frontend, UX/UI, 3D e animação, Python, PHP, JavaScript, MySQL, PostgreSQL, SQL Server, SQLite, Oracle, MongoDB e Firebase, Godot, Unity e Three.js. Entrega exatamente o pedido, com design único, testa sozinha com prints e corrige os erros.
---

# AbelhaSkill

Quatro promessas: **fazer tudo o que foi pedido, nada além disso, testado de verdade, sem cara de IA.** E gastando pouco.

`ABELHA` abaixo é `python3 "<pasta desta skill>/scripts/abelha.py"`, rodado na raiz do projeto do usuário (no Windows, `python`). `TESTAR` é o mesmo com `scripts/testar.py`. Sem Python, faça à mão: leia `data/catalogo.json` e confira com `git diff`.

## Qual caminho seguir

| Pedido | Faça |
|---|---|
| Pergunta | Responda. Não altere nada. |
| Correção ou ajuste pequeno | Etapa 2 (causa), mude o mínimo, prove que resolveu. Sem checklist, agentes nem arquivos extras. |
| Função nova em sistema existente | Pedido → Entender → Escopo → Código → Teste. Mantenha o visual que já existe. |
| Sistema, site ou redesenho completo | Todas as etapas |
| Jogo 3D | Todas as etapas, com `references/jogos-3d.md` antes do código |
| Aplicativo Android ou iOS | Todas as etapas, com `references/apps-mobile.md` antes de escolher a tecnologia |
| Logo, marca, banner ou apresentação | Pedido → `references/marca.md` → Teste com print |
| Testar e corrigir | `references/testes.md` |
| Testar a proteção | `references/seguranca.md` |

Leia só a referência que a etapa pede, nunca todas de uma vez:
`design.md` (visual, referências, paletas) · `movimento-3d.md` (3D, animação, GIF) · `backend.md` (API, Python, PHP, Node) · `banco.md` (MySQL, PostgreSQL, SQL Server, SQLite, Oracle, MongoDB, Redis, Firebase) · `jogos-3d.md` · `apps-mobile.md` · `marca.md` · `testes.md` · `seguranca.md` · `agentes.md` (trabalho grande em paralelo) · `outras-ias.md` (fora do Claude, ou modelo que se perde) · `mapa-e-memoria.md` (Graphify e Obsidian).

## 1. Pedido

Projeto existente: rode `ABELHA retomar` antes. Mostra em poucas linhas o pedido, o que falta, o design, as decisões, as lições e se há nota no Obsidian; havendo, `ABELHA memoria ler`.

Transforme a mensagem em itens que dá para conferir, um por exigência, com as palavras do usuário. Em trabalho grande, salve em `.abelha/pedido.md`:

```
- [ ] Login por e-mail e senha
- [ ] Relatório de vendas por período, com PDF
```

Releia a mensagem original e veja se algo ficou de fora. Pergunte **uma vez só**, e só o que muda o resultado. Em projeto com tela nova, essa mensagem sempre inclui:

> Tem algum site, print ou vídeo de referência para eu estudar? O que você gosta nele: cores, layout, animação ou jeito de usar?

Se ele não tiver ou mandar seguir, siga e diga em uma linha o que assumiu.

## 2. Entender e delimitar

**Entenda antes de mexer.** Leia o caminho inteiro do que vai mudar, da tela ao banco, e quem mais usa aquilo: `ABELHA mapa quem nome_da_funcao`. Projeto grande e desconhecido: `references/mapa-e-memoria.md`. Em correção, só edite quando souber completar:

> Problema: o que acontece e o que deveria acontecer. Causa: `arquivo:linha`, porque… Prova: o comando ou passo que falha agora e vai passar depois.

- Rode a prova **antes** de corrigir e veja falhar. Não falhou? Você ainda não reproduziu o problema.
- Não achou a causa? Diga o que descartou e o que falta. Não espalhe tentativas pelo código.
- Corrija a causa, não o sintoma, e no lugar onde ela nasce. O mesmo erro em outro ponto do mesmo fluxo faz parte do problema; fora dele, relate.
- O pedido contradiz o que o código mostra? Diga antes de editar.

Antes de editar um projeto existente:

`ABELHA escopo inicio caminho/arquivo.php "assets/css/*"`

- Mude apenas o que o pedido exige. Siga o estilo do código que já está lá.
- Não renomeie, reformate, atualize biblioteca nem "melhore" o vizinho.
- Viu outro problema? Relate em uma linha no fim. Não conserte sem ok.
- Precisa de arquivo fora do escopo para cumprir o pedido? Avise o motivo antes de mexer.

**Fez algo que não foi pedido?** Avise e desfaça, removendo só o que você mesmo acrescentou nesta tarefa. Código, arquivo ou dado que já existia nunca é apagado sem o usuário confirmar, mesmo parecendo sem uso.

## 3. Direção visual (só com tela nova ou redesenho)

Leia `references/design.md`. Depois:

1. `ABELHA ramo "pizzaria"` diz a ação principal, as seções, a prova, as funções e o que evitar. É ponto de partida: o pedido do usuário vence.
2. Tem site de referência? `TESTAR referencia URL` mede cores, letras, espaços e animações e salva os prints. Olhe os prints.
3. `ABELHA direcao --ramo "pizzaria"` sorteia três direções que evitam as já usadas.
4. `ABELHA mostrar CODIGO1 CODIGO2 CODIGO3 --ramo "pizzaria"` gera a prévia lado a lado em `.abelha/opcoes.html`. Mostre ao usuário e espere a escolha, salvo se ele mandou fazer direto.
5. `ABELHA usar CODIGO` guarda a escolha e cria `tokens.css` e `tokens.json`. Use só essas variáveis no código. `--densidade 1-10`: 2 para vitrine, 8 para painel.

**Dúvida pontual?** Consulte em vez de adivinhar: `ABELHA buscar "erro no formulário"`. Com `--em`: ux, app, grafico, icone, pagina, movimento, estilo, paleta, produto, par, fonte, logo, papelaria, slide, texto. Com `--tech`: laravel, react, nextjs, vue, flutter, react-native, swiftui, html-tailwind e outras 15. Os dados estão em inglês e são sugestão: vale o que o projeto e a documentação atual dizem.

## 4. Código

Entregue uma fatia completa por vez: banco, regra, tela e teste da mesma função, funcionando, antes da próxima.

- Use a tecnologia do projeto. Em projeto novo, escolha a mais simples que o servidor do usuário roda e diga qual.
- Código que um sênior escreveria à mão: nomes do negócio, funções curtas, sem camada para uso futuro, sem comentário que repete a linha.
- Nada de `TODO`, botão morto, dado falso passando por real, "resto igual" ou função pela metade. Se algo não dá para concluir, diga claramente.
- Não invente função, pacote ou parâmetro. Na dúvida, confira na versão instalada.
- Cuide do caminho ruim: vazio, erro, carregando, sem permissão, clique duplo, queda da conexão.

**Trabalho grande com partes independentes?** Se o programa tem subagentes, leia `references/agentes.md` e divida em segundo plano: um dono por arquivo, e a prova quem roda é você. Abaixo disso, sozinho é mais barato e melhor.

## 5. Teste, print e correção

Obrigatório antes de dizer que terminou, sem esperar o usuário pedir. Em projeto com tela, leia `references/testes.md`.

1. Rode a prova da etapa 2 e os testes da regra e da API.
2. `TESTAR site http://localhost:PORTA --cliques` abre as páginas em celular e computador, acha erros e tira print com o problema contornado. Para login, compra, cadastro ou jogo: `TESTAR plano arquivo.json`.
3. **Abra os prints e olhe.** Corrija a causa, uma por vez, e rode de novo até sair `CORRIGIDO`, sem `NOVO`.
4. `ABELHA visual PASTA`, `ABELHA desvio PASTA` (cores e letras fora do design) e `ABELHA escopo conferir` até ficarem limpos.
5. Marque `[x]` em `pedido.md` só no que você viu funcionando.

O teste serve só para corrigir. Não acrescente função nem mude o visual. Erro antigo, fora do pedido: mostre o print e pergunte.

Ajuste pequeno testa só o que mudou. Três tentativas falhas no mesmo erro: pare e explique.

## 6. Entrega e proteção

Resuma em até oito linhas: o que ficou pronto, como abrir, o que não foi testado, o que notou e não mexeu. Se o Obsidian estiver ligado, rode `ABELHA memoria salvar`.

Ao terminar um projeto completo, pergunte sempre:

> Quer que eu teste agora toda a proteção do sistema: login, permissões, dados pessoais, banco, uploads e configuração do servidor?

Só comece depois do sim, com `references/seguranca.md`.

## Gastar pouco

- Procure com busca e leia só o trecho necessário. Não releia o que já está na conversa.
- Edite o trecho; não reescreva o arquivo inteiro por causa de poucas linhas.
- Não cole na resposta código que já está no arquivo. Não narre cada passo.
- Conversa longa: marque o que está pronto em `pedido.md` e continue por `ABELHA retomar`, sem reler tudo.
- Junte comandos independentes e corte saídas longas (`| tail -20`).
- Economia nunca justifica pular item do pedido, teste ou proteção.

## Melhorar a cada uso

Quando o usuário corrigir você ou um erro custar tempo, guarde a regra curta:

`ABELHA licao "Neste projeto as datas chegam em UTC; converter só na tela"`

Escolha do usuário que vale para frente (regra de negócio, tecnologia, algo que ele recusou): `ABELHA decisao "Cancelamento até 5 minutos é grátis"`.

Nunca guarde senha, chave ou dado pessoal. Se a lição vale para qualquer projeto, ofereça no fim incluí-la nesta skill; só mude a skill se o usuário aceitar.
