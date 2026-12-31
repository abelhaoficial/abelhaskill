<p align="center">
  <a href="https://abelhaoficial.github.io/abelhaskill/"><img src="imagens/capa.gif" alt="AbelhaSkill: um favo em 3D em que cada célula usa uma das 36 paletas da skill" width="100%"></a>
</p>

<h1 align="center">Você pede. Ela faz, testa e conserta.</h1>

<p align="center">
Skill gratuita, em português, para o Claude, Codex, Cursor e outros assistentes<br>criarem sistemas, sites, aplicativos e jogos que não parecem feitos por IA.
</p>

<p align="center">
  <b><a href="https://abelhaoficial.github.io/abelhaskill/#experimentar">Digite o seu negócio e veja três designs na hora</a></b>
</p>

<p align="center">
  <a href="#instalar">Instalar</a> ·
  <a href="#o-que-ela-faz-por-você">O que ela faz</a> ·
  <a href="#suporte">Suporte</a> ·
  <a href="#apoie-com-pix">Apoie com Pix</a> ·
  <a href="README.en.md">English</a>
</p>

## Instalar

```bash
npx skills add abelhaoficial/abelhaskill
```

Depois é só pedir, do seu jeito:

> Use a AbelhaSkill e crie um sistema de encomendas para minha padaria, com aviso no WhatsApp e relatório por mês.

<details>
<summary>Outras formas de instalar</summary>

**Aplicativo do Claude:** baixe o [AbelhaSkill.skill](https://github.com/abelhaoficial/abelhaskill/raw/main/download/AbelhaSkill.skill) e adicione nas suas skills.

**Plugin do Claude Code:**

```
/plugin marketplace add abelhaoficial/abelhaskill
/plugin install abelhaskill@abelhaskill
```

**ChatGPT, Gemini, DeepSeek ou outra IA que não instala skills:** copie o [texto para colar](skills/abelhaskill/references/outras-ias.md#texto-para-colar) antes do seu pedido.

**Servidor MCP**, para programas que usam esse padrão. Baixe o projeto e registre:

```bash
git clone https://github.com/abelhaoficial/abelhaskill
claude mcp add abelhaskill -- python3 "$PWD/abelhaskill/skills/abelhaskill/scripts/mcp.py"
```

</details>

## O que ela faz por você

Imagine que você pediu o sistema da padaria. Acontece assim:

### 1. Ela anota tudo o que você pediu

Seu pedido vira uma lista: encomendas, aviso no WhatsApp, relatório por mês. Um item só é marcado como pronto depois que ela viu funcionando. **Nada fica pela metade.**

### 2. Você escolhe a cara do projeto

Ela pergunta se você tem um site que admira, estuda as cores e as letras dele e mostra três caminhos diferentes. Estes três são para a mesma pizzaria:

<img src="imagens/opcoes.png" alt="Três designs diferentes para a mesma pizzaria: um vermelho e amarelo, um claro com vinho e um preto com âmbar" width="100%">

**Seu projeto não sai igual ao do vizinho.** Ela lembra o que já usou e evita repetir.

### 3. Ela constrói sem bagunçar o que já existe

Mexe só no que você pediu. No fim, compara o projeto antes e depois: se algum arquivo mudou fora do combinado, ela avisa e desfaz. O que já era seu só é apagado se você confirmar.

Em correção, ela primeiro diz **qual é a causa, em que arquivo e linha, e como vai provar que resolveu**. Só depois mexe.

### 4. Ela abre a tela, acha o erro e conserta

Antes de dizer "pronto", ela usa o sistema como um cliente usaria, no tamanho de celular e de computador. O erro aparece contornado de vermelho no print. Ela corrige e testa de novo.

<img src="imagens/antes-depois.png" alt="Antes: faixa vazando da tela, imagem quebrada e campo sem rótulo, contornados em vermelho. Depois: a mesma página corrigida." width="100%">

### 5. Ela oferece testar a proteção

Com o projeto pronto, pergunta se você quer conferir login, permissões, banco de dados, envio de arquivos e dados pessoais. Você recebe a lista por gravidade e decide o que corrigir.

## O que dá para criar

| Você quer | Ela trabalha com |
|---|---|
| **Sistema ou painel** | PHP, Python, JavaScript e TypeScript |
| **Site ou loja** | 36 paletas, 30 pares de letras, 26 layouts, 15 animações e cenas 3D |
| **Marca** | Logo em SVG, guia de cores, banner, story e apresentação |
| **Aplicativo** | Android e iOS, com as exigências das lojas |
| **Jogo 3D** | Three.js, Godot, Unity, Unreal e Roblox |
| **Banco de dados** | MySQL, MariaDB, PostgreSQL, SQL Server, Oracle, SQLite, MongoDB, Redis, Firebase e Supabase |

## O avançado também é grátis

- **Conhece 50 tipos de negócio.** De barbearia a prefeitura: a ação que mais importa, o que não pode faltar e o que evitar.
- **Responde dúvidas de design na hora.** São 141 regras de boa usabilidade, 25 tipos de gráfico, 1.934 fontes do Google e guias para 23 tecnologias, como Laravel, React, Vue e Flutter. Você pergunta em português.
- **Cuida da marca.** Logo, papelaria, banner para rede social e apresentação para cliente.
- **Estuda sites de referência.** Mede cores, letras, espaços e animações de um endereço que você mandar.
- **Divide trabalho grande entre agentes.** Em programas com subagentes, as partes independentes andam em segundo plano, cada arquivo com um dono só, e o resultado é conferido no fim.
- **Conhece o código antes de mexer.** Com o [Graphify](https://github.com/Graphify-Labs/graphify) (opcional), mostra onde cada função está e quem a usa, e confirma com uma busca no texto. O mapa lê só o código, no seu computador.
- **Guarda a memória no seu Obsidian.** Se você quiser, cada projeto ganha uma nota com pedido, decisões e lições. O que você escrever na nota não é alterado.
- **Continua de onde parou.** Um resumo curto traz o que falta, sem reler a conversa inteira.
- **Vigia o design.** Mostra o arquivo e a linha quando uma cor ou letra foge do que foi escolhido.
- **Conversa com outros programas** pelo servidor MCP.
- **Aprende com o seu projeto.** Guarda suas correções para não repetir o erro.

<details>
<summary>Comandos, para quem programa</summary>

```bash
cd skills/abelhaskill/scripts
python abelha.py ramo "pizzaria"                       # o que esse negócio precisa ter
python abelha.py direcao --ramo "pizzaria"             # sorteia três direções
python abelha.py mostrar CODIGO CODIGO CODIGO          # prévia lado a lado
python abelha.py usar CODIGO                           # cria tokens.css e tokens.json
python abelha.py buscar "erro no formulário"           # regras de usabilidade
python abelha.py buscar "sessão" --tech laravel        # guia de uma tecnologia
python abelha.py retomar                               # onde o trabalho parou
python abelha.py tarefa abrir NOME --arquivos "api/*" --pedido "..."  # reserva arquivos para um agente
python abelha.py mapa quem calcular_total              # quem usa a função
python abelha.py memoria ligar "PASTA DO OBSIDIAN"     # liga a nota do projeto
python abelha.py memoria salvar                        # atualiza a nota
python abelha.py desvio PASTA                          # cores e letras fora do design
python abelha.py seguranca PASTA                       # triagem de riscos
python testar.py site http://localhost:8000 --cliques  # testa e tira prints
python testar.py referencia https://site.com.br        # mede um site de referência
```

O `abelha.py` só precisa de Python. O mapa completo usa o Graphify, com dois y no nome do pacote: `pip install graphifyy` (Python 3.11.5 ou mais novo). O `testar.py` usa também o Playwright: `pip install playwright && python -m playwright install chromium`.

A verificação de segurança encontra riscos comuns, mas nenhuma ferramenta garante proteção total.

</details>

## Feita por quem já coloca sistema no ar

A [Abelha Soluções](https://www.abelhasolucoes.com.br) cria sistemas para empresas e órgãos públicos. O que aprendemos em projetos como estes virou regra dentro da skill:

<img src="imagens/sistemas.jpg" alt="Telas do Bistrô, para restaurantes, e do Denuncia na Cidade, para moradores" width="100%">

[**Bistrô**](https://www.bistro.app.br): pedidos, mesas, cozinha e caixa para restaurantes. [**Denuncia na Cidade**](https://denuncianacidade.com.br): o morador registra o problema e acompanha a solução.

## Suporte

Encontrou um problema ou ficou com dúvida? Chame no WhatsApp: [**+55 (85) 98414-6479**](https://wa.me/5585984146479?text=Ol%C3%A1%21%20Preciso%20de%20ajuda%20com%20a%20AbelhaSkill.)

Mande um print, conte o que você pediu e o que saiu. Se preferir, abra uma [issue](https://github.com/abelhaoficial/abelhaskill/issues).

## Link Grupo
https://chat.whatsapp.com/Gg7BiC8niaNKCXTDlGy8wG

## Apoie com Pix

A AbelhaSkill é gratuita. Se ela economizou o seu tempo, colabore com **qualquer valor**.

<img src="imagens/pix.png" alt="QR Code do Pix da Abelha Soluções, chave CNPJ 50.891.115/0001-91" width="220">

**Chave Pix (CNPJ):**

```
50.891.115/0001-91
```

**Pix copia e cola:**

```
00020126360014br.gov.bcb.pix0114508911150001915204000053039865802BR5915ABELHA SOLUCOES6006BRASIL62070503***63042986
```

Confira no seu banco o nome de quem vai receber antes de confirmar. Uma estrela no projeto também ajuda muito.

## Créditos

A biblioteca do comando `buscar` usa dados do [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), de Next Level Builder, licença MIT ([aviso](skills/abelhaskill/licencas/ui-ux-pro-max.txt)). O restante do texto e do código é próprio, depois do estudo de projetos públicos: [frontend-design](https://github.com/anthropics/skills), [Impeccable](https://github.com/pbakaus/impeccable), [Taste Skill](https://github.com/Leonxlnx/taste-skill), [Hallmark](https://github.com/Nutlope/hallmark), [Unslop](https://github.com/heydamir/unslop) de Damir Sokolovsky (CC BY 4.0) e [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills).

Projeto independente, sem vínculo com a Anthropic. Licença [MIT](LICENSE).
