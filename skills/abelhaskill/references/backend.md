# Backend

## Antes da primeira linha

Defina em poucas linhas: quem usa e o que cada papel pode; dados e donos; ações com entrada, saída e erro; onde vai rodar. Leia a versão da linguagem e das dependências no projeto.

## Regras para qualquer linguagem

- Rota fina: valida, chama a regra, responde. Regra de negócio não conhece HTTP.
- Valide no servidor tudo o que vem de fora, por lista do que é permitido: tipo, tamanho, faixa.
- Toda ação confere **quem é** e **se este registro é dele**. Esconder botão não protege.
- Preço, desconto, papel e dono são calculados no servidor, nunca aceitos do navegador.
- Status certo: 400/422 entrada, 401 sem login, 403 sem permissão, 404, 409 conflito, 429 excesso, 500 falha. Um formato único de erro.
- Pagamento, pedido e webhook aceitam repetição sem duplicar: chave única gravada no banco. Webhook confere assinatura.
- Chamada externa tem tempo limite; repita só o que pode ser repetido, com espera crescente.
- E-mail, PDF e relatório demorado vão para fila ou tarefa agendada.
- Dinheiro em centavos inteiros ou decimal, nunca `float`. Data em UTC no banco, fuso só na tela.
- Segredos em variável de ambiente, com `.env.example` sem valores.
- Log com contexto e sem senha, token, cartão ou CPF. O usuário vê mensagem útil, não o erro interno.
- Lista sempre paginada.

## Python

Ambiente virtual e versões travadas · tipos nas funções públicas · FastAPI com Pydantic para API, Django quando precisar de admin e contas · `pathlib`, `with`, consultas com parâmetros · nunca `except:` vazio, argumento padrão mutável, `shell=True` ou `pickle` de fora · em rota `async`, nada que trave · `pytest` e `ruff`.

## PHP

`declare(strict_types=1)` · PDO com `ERRMODE_EXCEPTION`, `EMULATE_PREPARES` falso e `utf8mb4` · `password_hash` e `password_verify` · `htmlspecialchars` na saída · token CSRF em formulário · `session_regenerate_id(true)` no login · cookie `HttpOnly`, `Secure`, `SameSite` · só a pasta `public/` exposta; em hospedagem simples, bloqueie `.env`, `config`, `storage` e uploads executáveis.

## Node

TypeScript em projeto novo · validação com esquema na entrada · erro assíncrono tratado · nada pesado no laço principal · encerramento limpo · `npm ci` na publicação.

## Testes que valem

Para cada função importante: caso certo, entrada inválida, sem login, **usuário tentando o registro de outro**, repetição. Para defeito: primeiro o teste que falha, depois a correção.
