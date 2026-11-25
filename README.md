# 🛍️ Império Tech

E-commerce / catálogo de produtos eletrônicos com **Banco de Dados Poliglota**, desenvolvido em Python com Flask.

Cada banco de dados é usado no caso de uso em que é mais adequado:

| Banco | Responsabilidade |
|---|---|
| **Supabase (PostgreSQL)** | Login do administrador (Supabase Auth) e tabela `administradores`, que define quem tem permissão de acesso ao painel |
| **MongoDB Atlas** | Cadastro e armazenamento dos produtos (coleção `produtos`, documentos flexíveis) |
| **Redis Cloud** | Histórico de produtos visualizados recentemente, por visitante, com expiração automática |

```
Navegador ⇄ Flask ⇄ Supabase  (login e permissão)
                  ⇄ MongoDB   (produtos)
                  ⇄ Redis     (visualizados recentemente)
```

## Objetivos

**Objetivo geral:** desenvolver um e-commerce / catálogo de produtos aplicando o conceito de Banco de Dados Poliglota, com cada tecnologia usada no seu melhor caso de uso.

**Objetivos específicos**
- Interface gráfica acessível pelo navegador
- Autenticação do administrador com Supabase Auth
- Cadastro e armazenamento dos produtos no MongoDB
- Redis para o histórico de produtos visualizados recentemente
- Catálogo público com busca e filtro por categoria
- Carrinho de compras com controle de quantidades e cálculo do total
- Finalização do pedido por link do WhatsApp

## Funcionalidades

**Módulo administrativo (restrito)**
- Login com e-mail e senha pelo Supabase Auth
- Controle de acesso: só entra quem está na tabela `administradores`
- Painel protegido, com a quantidade de produtos cadastrados, disponíveis e indisponíveis
- Cadastro de produtos (nome, descrição, preço, categoria, marca, estoque, imagem por link e disponibilidade)
- Gerenciamento de produtos: listar, buscar, editar, ativar/desativar e excluir

**Módulo do cliente (público)**
- Catálogo com busca por nome e filtro por categoria
- Página de detalhes do produto, com especificações e estoque
- "Visualizados recentemente" (Redis)
- Carrinho de compras: adicionar, aumentar/diminuir quantidade, remover, esvaziar e total
- Botão **Comprar pelo WhatsApp**, que abre a conversa com o pedido formatado

## Telas do sistema

> As imagens ficam na pasta `docs/prints/`. Para cada tela abaixo, salve o print com o **mesmo nome de arquivo** indicado.

### Módulo do cliente

**Catálogo** — produtos vindos do MongoDB, com busca por nome e filtro por categoria.

![Catálogo](docs/prints/01-catalogo.png)

**Detalhes do produto** — preço, especificações e estoque.

![Detalhes do produto](docs/prints/02-produto.png)

**Visualizados recentemente** — histórico guardado no Redis.

![Visualizados recentemente](docs/prints/03-visualizados-recentemente.png)

**Carrinho de compras** — quantidades, subtotais e total.

![Carrinho](docs/prints/04-carrinho.png)

**Pedido no WhatsApp** — mensagem formatada gerada ao clicar em "Comprar pelo WhatsApp".

![Mensagem no WhatsApp](docs/prints/05-whatsapp.png)

### Módulo administrativo

**Login do administrador** — autenticação pelo Supabase.

![Login](docs/prints/06-login.png)

**Painel administrativo** — resumo de produtos cadastrados, disponíveis e indisponíveis.

![Painel](docs/prints/07-painel.png)

**Cadastro de produto** — grava o produto no MongoDB.

![Cadastro de produto](docs/prints/08-cadastro-produto.png)

**Gerenciamento de produtos** — editar, ativar/desativar e excluir.

![Gerenciamento de produtos](docs/prints/09-gerenciamento.png)

### Bancos de dados

**Supabase** — usuário administrador em Authentication.

![Supabase](docs/prints/10-supabase.png)

**MongoDB Atlas** — coleção `produtos`.

![MongoDB Atlas](docs/prints/11-mongodb.png)

**Redis** — chave `recentes:<visitante>` com os produtos visualizados e o tempo de expiração.

![Redis](docs/prints/12-redis.png)

## Tecnologias

Python 3 · Flask · Supabase · MongoDB (PyMongo) · Redis · HTML · CSS · Bootstrap 5

### Arquitetura em camadas

| Camada | Onde fica | Responsabilidade |
|---|---|---|
| Apresentação | `paginas/` e `arquivos_estaticos/` | Telas HTML com Bootstrap e CSS |
| Aplicação | `rotas/` e `servicos/` | Rotas do Flask e regras de negócio |
| Persistência | `configuracoes/` | Conexão com Supabase, MongoDB e Redis |

## Como executar

### 1. Pré-requisitos
Python 3.10 ou superior e contas gratuitas no Supabase, MongoDB Atlas e Redis Cloud.

### 2. Instalar as dependências
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows (PowerShell)
# source venv/bin/activate         # Linux / macOS
pip install -r requirements.txt
```

### 3. Configurar o Supabase
1. Crie um projeto no Supabase.
2. Em **Authentication → Users → Add user**, crie o administrador (marque *Auto Confirm User*).
3. No **SQL Editor**, execute:

```sql
create table if not exists public.administradores (
  id_usuario uuid primary key references auth.users(id) on delete cascade,
  criado_em timestamptz default now()
);

alter table public.administradores enable row level security;

create policy "administrador consulta a si mesmo" on public.administradores
  for select using (auth.uid() = id_usuario);

insert into public.administradores (id_usuario)
select id from auth.users where email = 'EMAIL_DO_ADMIN';
```

4. Em **Project Settings → API**, copie a *Project URL* e a chave pública (*anon* ou *publishable*). **Nunca use a chave `service_role`.**

### 4. Configurar o MongoDB Atlas
1. Crie um cluster gratuito (M0).
2. Em **Database Access**, crie um usuário com senha só de letras e números.
3. Em **Network Access**, libere o seu IP (ou `0.0.0.0/0` para testes).
4. Em **Connect → Drivers**, copie a string de conexão.

### 5. Configurar o Redis Cloud
Crie um banco gratuito e anote host, porta, usuário e senha. No plano gratuito, normalmente a conexão não usa TLS (`REDIS_SSL=false`).

### 6. Variáveis de ambiente
Copie `.env.example` para `.env` e preencha:

```env
SECRET_KEY=
NOME_LOJA=Império Tech
SUPABASE_URL=
SUPABASE_KEY=
MONGODB_URI=
MONGODB_DATABASE=imperiotech
REDIS_HOST=
REDIS_PORT=
REDIS_USERNAME=default
REDIS_PASSWORD=
REDIS_SSL=false
WHATSAPP_NUMERO=
```

- `SECRET_KEY`: gere com `python -c "import secrets; print(secrets.token_hex(32))"`
- `WHATSAPP_NUMERO`: DDI + DDD + número, só dígitos (ex.: `5586999999999`)

> ⚠️ O arquivo `.env` contém credenciais e **não deve ser enviado ao GitHub**.

### 7. Importar os produtos de exemplo
```bash
python popular_mongodb.py
```
Importa 36 produtos (4 por categoria, em 9 categorias) para o MongoDB. O script pede confirmação e **apaga os produtos existentes** antes de importar, então use-o apenas na carga inicial.

### 8. Executar
```bash
python app.py
```
- Catálogo: http://127.0.0.1:5000
- Administrador: http://127.0.0.1:5000/admin/login

## Estrutura do projeto

```
ImperioTech/
├── app.py                       inicialização do Flask
├── popular_mongodb.py           importação dos produtos de exemplo
├── requirements.txt
├── .env.example                 modelo de configuração (sem valores)
├── configuracoes/               conexões com Supabase, MongoDB e Redis
├── rotas/                       endereços do site
│   ├── produtos.py              catálogo e detalhe do produto
│   ├── autenticacao.py          login e saída
│   ├── administrador.py         painel, cadastro e gerenciamento de produtos
│   ├── carrinho.py              carrinho de compras
│   └── finalizacao.py           redirecionamento ao WhatsApp
├── servicos/                    regras de negócio
│   ├── servico_produtos.py      produtos (MongoDB)
│   ├── servico_cache.py         visualizados recentemente (Redis)
│   ├── servico_autenticacao.py  login e proteção de rotas (Supabase)
│   ├── servico_carrinho.py      regras do carrinho
│   └── servico_whatsapp.py      mensagem e link do pedido
├── paginas/                     templates HTML (Jinja2 + Bootstrap)
├── arquivos_estaticos/css/      estilo.css
├── dados/                       produtos_eletronicos.json
└── docs/prints/                 capturas de tela usadas no README
```

## Como os dados são usados

**MongoDB — coleção `produtos`:** cada produto é um documento; produtos de categorias diferentes podem ter campos diferentes (`especificacoes`).

```json
{
  "sku": "TV-004",
  "nome": "Philips Smart TV 43\" Full HD",
  "marca": "Philips",
  "categoria": "TVs",
  "descricao": "Smart TV compacta com Google TV e controle por voz.",
  "preco": 1599.0,
  "preco_antigo": 1899.0,
  "estoque": 34,
  "imagem": "",
  "especificacoes": { "painel": "LED", "sistema": "Google TV" },
  "destaque": false,
  "ativo": true
}
```

**Redis — histórico de visualizações:** lista `recentes:<id_do_visitante>`, com no máximo 4 produtos (`LTRIM`), sem repetição (`LREM`), do mais novo ao mais antigo (`LPUSH`) e expiração de 24 horas (`EXPIRE`). Se o Redis estiver indisponível, o catálogo continua funcionando, só sem o histórico.

**Supabase — tabela `administradores`:** ter conta no Supabase não dá acesso ao painel; o usuário precisa estar nesta tabela. Ela é protegida por RLS (Row Level Security).

**Carrinho:** fica na sessão do Flask e guarda só `{id_do_produto: quantidade}`. Preços, estoque e total são sempre recalculados no servidor a partir do MongoDB.

## Mensagem enviada ao WhatsApp

```
Olá! Gostaria de realizar o seguinte pedido:

2x Produto A - R$ 1.198,00
1x Produto B - R$ 249,90

Total: R$ 1.447,90

Aguardo confirmação. Obrigado!
```

## Segurança

- Credenciais apenas em variáveis de ambiente (`.env` fora do Git)
- Painel exige login no Supabase **e** presença na tabela `administradores`
- Preços e estoque validados no servidor, nunca recebidos do navegador
- Sessão do Flask assinada com `SECRET_KEY`
- Busca por nome com caracteres especiais escapados

## Critérios de teste

| Teste | Situação |
|---|---|
| Administrador entra pelo Supabase | ✅ Implementado |
| Cadastrar produto e confirmar no MongoDB | ✅ Implementado |
| Produto novo aparece no catálogo | ✅ Implementado |
| Registro de visualizações no Redis | ✅ Implementado |
| Recuperar os produtos visualizados recentemente | ✅ Implementado |
| Adicionar ao carrinho, alterar quantidades e remover | ✅ Implementado |
| Finalizar a compra com link e mensagem do WhatsApp | ✅ Implementado |
| Atualizar um produto e ver a alteração no catálogo | ✅ Implementado |
| Desativar um produto e confirmar que some do catálogo | ✅ Implementado |

