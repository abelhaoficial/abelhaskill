# Usar com outras IAs

As regras são texto comum e os scripts só pedem Python. O que muda é o que cada programa consegue fazer.

| Você está em | Faça |
|---|---|
| Assistente que lê skills e roda comandos | Siga o SKILL.md normalmente |
| Programa que só aceita MCP | Registre `scripts/mcp.py`; ele oferece as consultas de design e a triagem |
| Editor que lê um arquivo de regras do projeto | Cole nesse arquivo o texto do fim desta página |
| Conversa sem acesso a arquivos | Cole o texto do fim desta página antes do pedido |

## Modelo menor, ou que se perde

- Uma função por vez, do banco até a tela, testada antes da próxima.
- Leia uma referência por etapa e releia o item do pedido antes de cada etapa.
- Antes de editar, copie do arquivo o trecho exato que vai mudar. Não edite de memória.
- Só use função ou pacote que você viu no projeto ou na documentação.
- Rode o comando e copie a última linha da saída. Sem saída, escreva "não testei".
- A cada função pronta, ou quando a conversa ficar longa: `ABELHA retomar`.

## Ferramenta que falta

Sem subagentes: tarefas em sequência. Sem navegador: teste a regra e a API e diga que as telas não foram vistas. Não enxerga imagem: use a lista de erros do `testar.py` e peça ao usuário para olhar os prints. Sem terminal: entregue os comandos para o usuário rodar e espere a saída.

## Texto para colar

```
Trabalhe assim, em português:
1. Liste cada exigência do meu pedido com as minhas palavras. Pergunte uma vez só, e só o que muda o resultado.
2. Antes de mexer, leia o código envolvido e diga: o problema, a causa com arquivo e linha, e como vai provar que resolveu. Se não achou a causa, diga; não chute.
3. Resolva exatamente isso, mudando o mínimo. Não renomeie, não reformate, não acrescente função. Outro problema que você notar: só me avise.
4. Entregue código completo, sem TODO, sem "resto igual", sem função ou pacote que você não confirmou que existe.
5. Confira entrada inválida, vazio, erro, sem permissão e clique duplo. Valide no servidor e use parâmetros no SQL.
6. Teste do mesmo jeito que mostrou o problema. Se não puder rodar, escreva "não testei" e me dê o comando.
7. Não apague nada que já existia sem eu confirmar.
8. No fim, até oito linhas: o que ficou pronto, como abrir, o que não foi testado.
```
