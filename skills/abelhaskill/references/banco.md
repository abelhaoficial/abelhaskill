# Banco de dados

Descubra o banco **e a versão** antes de escrever (`SELECT VERSION()`, `SELECT @@VERSION`, `sqlite_version()`). SQL que serve em um falha no outro.

## Escolher em projeto novo

- **MySQL ou MariaDB:** hospedagem comum com PHP. **PostgreSQL:** sistema com muitas regras, relatórios, mapas ou vários clientes. **SQLite:** aplicativo local, protótipo, um servidor com pouca escrita. **SQL Server ou Oracle:** quando a empresa já usa.
- **MongoDB:** documentos que variam muito. **Redis:** cache, fila, limite de acesso; nunca a única cópia. **Firebase ou Supabase:** aplicativo com tempo real e pouco servidor.
- Venda, estoque, dinheiro e escola são relacionais. Não troque o banco existente sem pedido.

## Modelar

- Tabela é uma coisa do negócio. Escreva as perguntas que o sistema fará e modele para elas.
- Chave primária, estrangeira, `NOT NULL`, `UNIQUE` e `CHECK` no banco, não só no código.
- Dinheiro em `DECIMAL` ou centavos. Data com fuso definido. Documento, CEP e telefone são texto.
- Guarde o preço praticado no item da venda; o do produto muda.
- Vários clientes: `empresa_id` em toda tabela, consulta e começo de índice.
- JSON só para dado que varia e quase não é filtrado.
- Exclusão lógica só com motivo: afeta `UNIQUE` e todas as consultas.

## Consultar

- Sempre com parâmetros. Coluna ou ordenação vinda do usuário passa por lista permitida.
- Só as colunas usadas. Sem consulta dentro de laço: `JOIN` ou `IN`.
- `JOIN` que multiplica linhas infla `SUM`: agregue antes de juntar.
- `NOT IN` com nulo não devolve nada: use `NOT EXISTS`.
- Função sobre a coluna mata o índice: `WHERE data >= ? AND data < ?`, não `YEAR(data) = ?`.
- Índice para `WHERE`, `JOIN` e `ORDER BY` reais: igualdade primeiro, faixa depois. Índice demais atrasa a gravação.
- Lista grande: cursor (`WHERE id < ? ORDER BY id DESC LIMIT 50`).
- Relatório: funções de janela e CTE antes de trazer tudo para o código.

**Está lento?** Meça, leia o plano, mude uma coisa, meça de novo com volume parecido com o real. `EXPLAIN ANALYZE` executa o comando: cuidado com `UPDATE` e `DELETE`.

## Gravar

- Operações dependentes em transação curta, sem chamada externa no meio.
- Estoque e saldo: `SET qtd = qtd - ? WHERE id = ? AND qtd >= ?` e confira as linhas afetadas, ou trave a linha.
- Duplicidade se evita com `UNIQUE` e tratamento do conflito; checar antes não basta.
- Impasse acontece: trave sempre na mesma ordem e repita a transação inteira.
- Carga grande em lotes.

## O que muda em cada banco

| Banco | Atenção |
|---|---|
| **MySQL / MariaDB** | InnoDB e `utf8mb4` · modo estrito ligado · `ON DUPLICATE KEY UPDATE` · alteração de tabela encerra a transação aberta · `EXPLAIN ANALYZE` no MySQL 8, `ANALYZE SELECT` no MariaDB · MariaDB não é idêntico: confira JSON e funções novas |
| **PostgreSQL** | `timestamptz`, `IDENTITY`, `ON CONFLICT`, `RETURNING` · chave estrangeira não cria índice · `CREATE INDEX CONCURRENTLY` em produção, fora de transação · índice parcial · GIN para `jsonb` e busca · segurança por linha · agrupador de conexões |
| **SQL Server** | `OFFSET … FETCH` · `NVARCHAR` com parâmetro do mesmo tipo, senão ignora o índice · `SCOPE_IDENTITY()` ou `OUTPUT` · `TRY…CATCH` com `XACT_ABORT ON` · `NOLOCK` lê dado errado; avalie `READ_COMMITTED_SNAPSHOT` · procure plano ruim por parâmetro |
| **Oracle** | Texto vazio é nulo · `FETCH FIRST` a partir do 12c · variáveis de ligação · `MERGE` · alteração de estrutura confirma a transação |
| **SQLite** | `PRAGMA foreign_keys=ON` em **cada** conexão · WAL e `busy_timeout` · um escritor por vez · tabelas `STRICT` · não coloque em pasta de rede |
| **MongoDB** | Modele pela leitura; junte o que é lido junto, sem lista que cresce sem fim (limite de 16 MB) · validação de esquema · índice na ordem igualdade, ordenação, faixa · nunca passe objeto do usuário direto ao filtro |
| **Redis** | Validade em toda chave de cache · `SCAN`, nunca `KEYS` · limite de memória definido · senha e rede fechada |
| **Firebase / Supabase** | A regra de acesso **é** a segurança: nunca `if true` nem tabela sem RLS · teste as regras com dois usuários · Firestore cobra por leitura: pagine · chave de serviço só no servidor |

## Mudar estrutura

- Só por arquivo de migração, com o caminho de volta escrito e testado em cópia.
- Em produção, por partes: criar coluna, publicar código compatível, copiar em lotes, só depois remover a antiga.
- `DROP`, `TRUNCATE`, `UPDATE` ou `DELETE` amplo, ou migração em produção: mostre o comando e quantas linhas afeta, confirme backup restaurável e **espere o ok**.
- A aplicação usa usuário com permissão mínima, nunca `root` ou `sa`.
- Backup só existe depois de restaurado em teste. Combine frequência e quanto dado aceita perder.
