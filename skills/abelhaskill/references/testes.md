# Testar, fotografar e corrigir

O teste existe para **corrigir**, não para mudar. Ele nunca vira desculpa para função nova, redesenho ou faxina.

## O ciclo

1. Rode o sistema em local, com banco e contas de teste. Nunca use dados de clientes.
2. `TESTAR site http://localhost:8000 --cliques` percorre as páginas em 360 e 1280px.
3. Leia os códigos de erro e **abra os prints**: o elemento com problema sai contornado em vermelho. Sem erro na lista, abra mesmo assim um print de celular e um de computador; o script não enxerga feiura, texto errado nem conta errada.
4. Para cada função pedida, escreva um plano que faz o que o usuário faria.
5. Corrija **um erro por vez**, do ALTO ao BAIXO: reproduzir → achar a causa → mudar o mínimo → rodar de novo.
6. A nova rodada diz `CORRIGIDO`, `CONTINUA` ou `NOVO`. Um `NOVO` depois da correção é regressão sua: resolva antes de seguir.
7. Pare quando não houver ALTO nem MEDIO sem explicação. Três tentativas falhas no mesmo erro: pare, mostre o print, o que já tentou e a causa provável.

`TESTAR` é `python3 "<pasta desta skill>/scripts/testar.py"`. Se faltar o Playwright, diga o que será instalado e peça ok. Sem navegador possível, avise que as telas não foram testadas.

## O que corrigir sozinho

| Erro | Ação |
|---|---|
| Nasceu nesta tarefa, ou impede algo pedido | Corrija sem perguntar |
| Já existia, fora do pedido | Mostre o print e pergunte |
| A correção exige mudar visual, regra ou dado existente | Pergunte |

Nunca esconda um erro para o teste passar: sem `try` vazio, `@` no PHP, `overflow:hidden` só para tapar rolagem, teste apagado ou número esperado alterado.

## Plano

```json
{ "url": "http://localhost:8000/login", "tela": [390, 844], "toque": true,
  "passos": [
    {"escrever": ["#email", "teste@exemplo.com"]},
    {"escrever": ["#senha", "senha-de-teste"]},
    {"clicar": "button[type=submit]"},
    {"ver_texto": ["h1", "Pedidos"]},
    {"guardar_sessao": ".abelha/sessao.json"},
    {"foto": "pedidos"} ] }
```

Passos: `abrir`, `clicar`, `tocar`, `escrever`, `escolher`, `arquivo`, `tecla`, `segurar`, `esperar`, `ver_texto`, `verdade` (expressão JavaScript), `fps`, `foto`, `guardar_sessao`. Telas com login: use `--sessao .abelha/sessao.json`. Deixe `.abelha/` fora do git e do servidor publicado.

Confira o valor **antes** da ação, senão o teste passa sem provar nada.

## O que tentar quebrar

Campo vazio · texto enorme · acento, emoji e aspas · número negativo, zero e com vírgula · clique duplo em salvar · voltar e recarregar no meio · sessão vencida · dois usuários no mesmo registro · lista vazia e com mil itens · internet lenta ou caída · data de virada de mês e ano · permissão negada.

Regra e API: teste automatizado do projeto (PHPUnit, pytest, Vitest), sem navegador. É mais rápido e barato.

## Relato

"Testei X páginas e Y fluxos. Corrigi: … Não testei: …" Só escreva que funciona o que você viu funcionar.
