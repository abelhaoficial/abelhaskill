# Vários agentes ao mesmo tempo

Para que serve: cada agente lê muito e devolve pouco, e a conversa principal fica livre para decidir. O total de tokens **sobe**; o ganho é tempo e contexto limpo. Por isso só vale em trabalho grande.

## Quando dividir

| Situação | Faça |
|---|---|
| Correção, ajuste, uma tela, até uns 5 arquivos | Sozinho |
| Procurar algo espalhado em muitos arquivos | 1 agente só de leitura, que devolve arquivo:linha |
| Duas ou mais partes grandes que não dependem uma da outra | 1 agente por parte, no máximo 4 |
| Uma parte precisa do resultado da outra | Em sequência, não em paralelo |
| Dois precisam mudar o mesmo arquivo | Um agente só |

Seu programa não tem subagentes? Use as mesmas tarefas, uma por vez, com `ABELHA retomar` entre elas.

## Antes de abrir

O principal decide e escreve primeiro o que é comum a todos: nomes de tabelas e campos, formato da API, tokens de design. Sem esse contrato, as partes não encaixam. Depois, para cada parte:

`ABELHA tarefa abrir relatorio --arquivos "api/relatorio.php" "telas/relatorio/*" --pedido "Relatório de vendas por período, com PDF" --prova "php testes/relatorio.php"`

O comando recusa arquivo que já pertence a outra tarefa aberta e imprime o texto para entregar ao agente. Acrescente ao texto o contrato e os arquivos que ele deve ler: o agente **não viu a conversa**.

## Enquanto rodam

- Abra em segundo plano os que são independentes, todos de uma vez.
- Não refaça o que delegou. Adiante outra parte, em outros arquivos.
- Banco, pacotes, configuração e arquivos comuns são só do principal.
- Agente que precisa de arquivo de outro para e avisa; não edita.

## Quando voltam

O relato do agente não é prova. O principal:

1. Olha o que mudou de verdade (`git diff` ou os arquivos).
2. Roda a prova ele mesmo.
3. `ABELHA tarefa fechar relatorio --resultado "PDF abre com 3 vendas de teste"`.
4. No fim, testa tudo junto: o erro costuma estar no encaixe. `ABELHA escopo conferir` acusa tarefa aberta e arquivo fora do combinado.

Falhou? Devolva ao mesmo agente com a mensagem de erro exata, uma vez. Falhou de novo, o principal assume.
