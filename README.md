<p align="center">
  <a href="https://www.abelhasolucoes.com.br"><img src="imagens/capa.gif" alt="AbelhaSkill: um favo em 3D em que cada célula usa uma das 36 paletas da skill" width="100%"></a>
</p>

<p align="center">
  <a href="#instalar">Instalar</a> ·
  <a href="#o-que-ela-faz">O que ela faz</a> ·
  <a href="#apoie-com-pix">Apoie com Pix</a> ·
  <a href="https://www.abelhasolucoes.com.br">Site da Abelha Soluções</a> ·
  <a href="README.en.md">English</a>
</p>

# AbelhaSkill

Skill em português para o Claude e outros assistentes de programação. Ela cria sistemas, sites, aplicativos e jogos 3D com visual próprio, faz só o que você pediu e testa na tela antes de dizer que terminou.

## Instalar

**Claude Code, Codex, Cursor e outros:**

```bash
npx skills add abelhaoficial/abelhaskill
```

**Como plugin do Claude Code:**

```
/plugin marketplace add abelhaoficial/abelhaskill
/plugin install abelhaskill@abelhaskill
```

**Aplicativo do Claude:** baixe o [AbelhaSkill.skill](https://github.com/abelhaoficial/abelhaskill/raw/main/download/AbelhaSkill.skill) e adicione nas suas skills.

Depois, peça normalmente:

> Use a AbelhaSkill e crie um sistema de pedidos para minha padaria, com PHP e MySQL.

## O que ela faz

| Problema de programar com IA | Como a AbelhaSkill trata |
|---|---|
| "Quase certo", mas pula partes | Transforma o pedido em lista e só marca o que viu funcionando |
| Mexe no que ninguém pediu | Compara o projeto antes e depois e mostra o que saiu do pedido |
| Todo site sai igual | Sorteia paleta, fontes, layout, animação e arte, evitando o que já usou |
| Diz que funciona sem abrir | Abre no celular e no computador, tira print do erro, corrige e testa de novo |
| Gasta tokens demais | Lê só o guia da etapa e edita só o trecho necessário |
| Deixa brechas | Ao terminar, pergunta se você quer testar toda a proteção do sistema |

### Testa, fotografa e corrige

<img src="imagens/teste.png" alt="À esquerda, página de teste com elementos com erro contornados em vermelho. À direita, jogo 3D de teste jogado pelo robô." width="100%">

À esquerda, uma página com defeitos plantados: o testador contorna cada problema. À direita, um jogo 3D de teste em que o robô andou e pegou os itens. A cada rodada, ele diz o que foi `CORRIGIDO`, o que `CONTINUA` e o que é `NOVO`.

### Áreas

- **Sistemas e APIs:** PHP, Python, JavaScript e TypeScript
- **Bancos:** MySQL, MariaDB, PostgreSQL, SQL Server, Oracle, SQLite, MongoDB, Redis, Firebase e Supabase
- **Design:** 36 paletas com contraste conferido, 30 pares de fontes, 26 layouts, 15 animações e 14 estilos de arte
- **Jogos 3D:** Three.js, Godot, Unity, Unreal e Roblox
- **Aplicativos:** Android e iOS, com as regras das lojas
- **Proteção:** roteiro baseado no OWASP Top 10 de 2025 e na LGPD

Antes de criar uma tela, ela pergunta se você tem sites de referência para estudar.

## Usar as ferramentas sozinhas

```bash
python skills/abelhaskill/scripts/abelha.py direcao --tipo vender --clima comida,quente
python skills/abelhaskill/scripts/abelha.py seguranca .
python skills/abelhaskill/scripts/testar.py site http://localhost:8000 --cliques
```

O `abelha.py` só precisa de Python. O `testar.py` também usa o Playwright:

```bash
pip install playwright && python -m playwright install chromium
```

## O que ainda não foi testado

O testador e os scripts passaram em projetos de teste com PHP, SQLite e Three.js. Os guias de Godot, Unity, Unreal, aplicativos nativos e dos outros bancos ainda não passaram por projeto real. Usou em algum? [Conte como foi](https://github.com/abelhaoficial/abelhaskill/issues).

A verificação de segurança reduz riscos, mas não garante proteção total.

## Apoie com Pix

A AbelhaSkill é gratuita. Se ela economizou seu tempo, colabore com **qualquer valor** para a gente continuar melhorando.

<img src="imagens/pix.png" alt="QR Code do Pix da Abelha Soluções, chave CNPJ 50.891.115/0001-91" width="220">

**Chave Pix (CNPJ):**

```
50.891.115/0001-91
```

**Pix copia e cola:**

```
00020126360014br.gov.bcb.pix0114508911150001915204000053039865802BR5915ABELHA SOLUCOES6006BRASIL62070503***63042986
```

Antes de confirmar, confira no seu banco o nome de quem vai receber. Sem dinheiro agora? Uma estrela no projeto e uma indicação já ajudam.

## Contribuir

Achou um erro ou tem uma paleta, um layout ou uma regra que faltou? Abra uma [issue](https://github.com/abelhaoficial/abelhaskill/issues) ou envie um pull request. Conte o que você pediu, o que saiu e o que esperava.

## Créditos

Feita pela [Abelha Soluções](https://www.abelhasolucoes.com.br), que cria sistemas sob medida para empresas e órgãos públicos.

Texto e código próprios, depois do estudo de projetos públicos: [frontend-design](https://github.com/anthropics/skills), [Impeccable](https://github.com/pbakaus/impeccable), [Taste Skill](https://github.com/Leonxlnx/taste-skill), [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), [Hallmark](https://github.com/Nutlope/hallmark), [Unslop](https://github.com/heydamir/unslop) de Damir Sokolovsky (CC BY 4.0) e [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills).

Projeto independente, sem vínculo com a Anthropic. Licença [MIT](LICENSE).
