# Teste de proteção

Serve para proteger o sistema do próprio usuário.

## Limites

- Teste só o que o usuário possui ou tem autorização para testar. Site de terceiro, não.
- Prefira ambiente local ou cópia, com contas e dados falsos. Em produção, só leitura e só com ok específico.
- Nada de derrubar serviço, apagar dado, extrair dado real ou testar senha em massa. Prove com o menor pedido possível.
- Achou senha ou chave? Não a repita na conversa; diga o arquivo e a linha.

## 1. Triagem

`ABELHA seguranca .` (o mesmo `abelha.py` do SKILL.md) e o verificador do gerenciador de pacotes: `npm audit`, `composer audit` ou `pip-audit`. Confirme cada achado no código: padrão de texto erra nos dois sentidos.

## 2. Mapa

Liste todas as entradas (rotas, formulários, uploads, webhooks, tarefas) com: precisa de login? qual papel? que registro toca? A rota esquecida costuma ser o furo.

## 3. Roteiro (base: OWASP Top 10 de 2025)

| Área | Tente provar que falha |
|---|---|
| Acesso | Usuário A abre, altera e apaga registro do B trocando o `id`; usuário comum chama rota de admin; empresa vê dados de outra; servidor busca URL interna enviada pelo usuário |
| Configuração | `.env`, `.git`, backup ou listagem de pasta abertos; depuração ligada; CORS aberto; painel com senha padrão; faltam HTTPS, HSTS, CSP, `nosniff` |
| Dependências | Pacote vulnerável, abandonado ou de nome estranho; versões sem trava |
| Criptografia | Senha sem Argon2id ou bcrypt; dado sensível aberto; token previsível |
| Injeção | SQL, comando, HTML e modelo com entrada do usuário, inclusive em ordenação e filtros |
| Projeto | Preço ou desconto alterado no navegador; cupom reutilizado; duas compras simultâneas do último item |
| Login | Sem limite de tentativas; resposta revela se o e-mail existe; sessão não muda no login nem morre na saída; recuperação reutilizável |
| Integridade | Webhook sem assinatura; objeto serializado vindo de fora |
| Registro | Login falho e ação de admin sem log; log com senha ou CPF |
| Falhas | Erro mostra caminho ou SQL; em exceção o sistema libera em vez de negar |

**Uploads:** tipo pelo conteúdo, tamanho, nome gerado, fora da pasta pública ou sem execução.
**Formulários:** CSRF em toda ação que altera com sessão por cookie.
**Aplicativo:** nenhum segredo dentro do pacote; token no cofre do sistema.

## 4. Dados pessoais (LGPD)

Que dados são coletados e para quê; se algum sobra; quem acessa; por quanto tempo ficam; como o titular pede cópia e exclusão; se o backup é cifrado e já foi restaurado em teste. Aponte o que falta e sugira um profissional jurídico para a parte legal.

## 5. Relatório

Por gravidade, uma linha cada: **o que é · onde (arquivo:linha) · como confirmou · o que alguém conseguiria · correção**. Separe "confirmado" de "suspeita". Diga o que não foi testado. Nunca escreva "100% seguro".

Pergunte o que corrigir. Corrija só o aprovado, comece pelo grave, repita o teste que falhava e deixe-o como teste automático.
