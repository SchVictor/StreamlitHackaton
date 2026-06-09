<div align="center">

<img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
<img src="https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white"/>
<img src="https://img.shields.io/badge/ReportLab-PDF-blue?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Status-MVP%20Hackathon-success?style=for-the-badge"/>

# 🎓 UniChamados
### Sistema Web de Gerenciamento de Chamados Universitários

> **MVP desenvolvido em 2 dias para Hackathon Universitário.**  
> Plataforma completa de Help Desk para universidades — sem banco de dados, 100% em Python com Streamlit.

[🚀 Como Rodar](#-como-rodar) • [✨ Funcionalidades](#-funcionalidades) • [📸 Telas](#-telas-do-sistema) • [🏗️ Arquitetura](#️-arquitetura) • [👥 Perfis de Acesso](#-perfis-de-acesso)

</div>

---

## 🎯 Sobre o Projeto

O **UniChamados** é um sistema web completo de gerenciamento de chamados universitários construído como MVP para um hackathon de 2 dias. A proposta era entregar uma solução funcional, visualmente profissional e didática — sem dependências externas de banco de dados.

Toda a persistência de dados é feita via `st.session_state` do Streamlit, simulando tabelas relacionais com listas de dicionários. O sistema suporta três perfis de usuário com painéis e menus completamente distintos.

---

## 🚀 Como Rodar

### Pré-requisitos

- Python 3.9 ou superior
- pip

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/unichamados.git
cd unichamados

# 2. (Opcional) Crie um ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instale as dependências
pip install streamlit pandas plotly reportlab

# 4. Execute o sistema
streamlit run app.py
```

O sistema abrirá automaticamente em `http://localhost:8501`

### Credenciais de Demonstração

| Perfil | Usuário | Senha |
|--------|---------|-------|
| 🎒 Aluno | `aluno` | `123` |
| 👔 Funcionário | `funcionario` | `123` |
| ⚙️ Administrador | `admin` | `123` |

---

## ✨ Funcionalidades

### 🎒 Painel do Aluno
- **Home** com resumo de chamados e notificações recentes
- **Abrir Chamado** — formulário com título, descrição, categoria dinâmica e prioridade
- **Meus Chamados** — listagem com filtros por status e indicadores de SLA
- **Histórico** — timeline completa de todas as movimentações de cada chamado
- **Notificações** — alertas de atualizações em tempo real

### 👔 Painel do Funcionário
- **Home** personalizada com chamados atribuídos e atalhos
- **Chamados Atribuídos** — filtros avançados por status, categoria e prioridade
- **Atualização inline** — muda status e adiciona resposta direto no card
- **Histórico de Atendimentos** — consulta todas as movimentações por chamado
- **Notificações** — alertas de novas atribuições

### ⚙️ Painel do Administrador
- **Home** com visão executiva do sistema
- **Dashboard Analítico** — 4 gráficos Plotly (status, categoria, prioridade, ranking)
- **Monitoramento de SLA** — alertas verde/amarelo/vermelho por prazo
- **Gerenciamento de Chamados** — filtros avançados com 7 critérios simultâneos
- **Atribuição de Responsáveis** — vincula funcionários a chamados
- **CRUD de Usuários** — cadastrar, editar, filtrar e excluir usuários
- **CRUD de Categorias** — alimenta automaticamente os formulários
- **Controle de Estoque** — inventário com edição e campo de observação
- **Módulo de Empréstimos** — controle de retirada, devolução e status automático
- **Exportação PDF** — relatórios de chamados e estoque via ReportLab

---

## 📸 Telas do Sistema

```
┌─────────────────────────────────────────────────────────────┐
│  🎓 UniChamados                          [Notificações 🔔]   │
│─────────────────────────────────────────────────────────────│
│  Sidebar                │  Área Principal                   │
│  ─────────              │  ──────────────                   │
│  👤 Carlos Admin        │  📊 Dashboard                     │
│  Administrador          │                                   │
│                         │  [Total] [Abertos] [Em Análise]   │
│  📌 Navegação           │  [Em Atend.][Resolvidos][Cancel.] │
│  🏠 Home                │                                   │
│  📊 Dashboard  ←        │  🍩 Chamados por Status           │
│  📋 Chamados            │  📊 Chamados por Categoria        │
│  👥 Usuários            │  📊 Chamados por Prioridade       │
│  🗂️ Categorias          │  🏆 Ranking de Categorias         │
│  📦 Estoque             │                                   │
│  🔄 Empréstimos         │  ⏱️ Monitoramento de SLA          │
│  📄 Relatórios          │  ✅ verde  ⚠️ amarelo  🔴 vermelho │
│                         │                                   │
│  [🚪 Sair]              │                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Arquitetura

O projeto foi estruturado em um único arquivo `app.py` para facilitar a execução durante o hackathon, com separação lógica clara por responsabilidade:

```
app.py (1.684 linhas)
│
├── ⚙️  Configuração e CSS
│       set_page_config + estilos injetados (badges, cards, timeline, SLA)
│
├── 🗃️  Dados e Constantes
│       USUARIOS_HARDCODED, ESTOQUE_INICIAL, TODOS_STATUS, SLA_HORAS
│
├── 🧠  inicializar_session_state()
│       Cria todas as "tabelas" em memória na primeira execução
│       chamados | usuarios | categorias | historico_atendimentos
│       notificacoes | estoque | emprestimos
│
├── 🔧  Funções Auxiliares (helpers)
│       abrir_chamado() | atualizar_chamado() | registrar_historico()
│       calcular_sla()  | criar_notificacao() | get_badge_*()
│
├── 📄  Exportação PDF (ReportLab)
│       gerar_pdf_chamados() | gerar_pdf_estoque()
│
├── 🧭  renderizar_sidebar()
│       Login | Menu dinâmico por perfil | Métricas resumidas
│
└── 📱  Páginas (uma função por tela)
        pagina_home()              – todos os perfis
        pagina_abrir_chamado()     – aluno
        pagina_meus_chamados()     – aluno
        pagina_historico_aluno()   – aluno
        pagina_chamados_atribuidos()– funcionário
        pagina_historico_func()    – funcionário
        pagina_notificacoes()      – todos os perfis
        pagina_dashboard()         – admin
        pagina_chamados_admin()    – admin
        pagina_usuarios()          – admin
        pagina_categorias()        – admin
        pagina_estoque()           – admin
        pagina_emprestimos()       – admin
        pagina_relatorios()        – admin
```

### Estrutura de Dados (session_state)

```python
# Chamado
{
    "id": int,
    "titulo": str,
    "descricao": str,
    "categoria": str,        # dinâmico — vem do módulo de categorias
    "prioridade": str,       # "Baixa" | "Média" | "Alta"
    "status": str,           # "Aberto" | "Em Análise" | "Em Atendimento" | "Resolvido" | "Cancelado"
    "autor": str,
    "responsavel": str,
    "resposta": str,
    "data_abertura": str
}

# Histórico (imutável — nunca apagado)
{
    "chamado_id": int,
    "status": str,
    "mensagem": str,
    "data": str,
    "responsavel": str
}

# Usuário
{
    "id": int,
    "nome": str,
    "email": str,
    "senha": str,
    "tipo": str,             # "aluno" | "funcionario" | "admin"
    "matricula": str
}

# Notificação
{
    "id": int,
    "usuario": str,
    "mensagem": str,
    "data": str,
    "lida": bool
}

# Empréstimo
{
    "id": int,
    "equipamento": str,
    "aluno": str,
    "data_retirada": str,
    "data_devolucao_prevista": str,
    "data_devolucao_real": str | None,
    "status": str            # "Emprestado" | "Devolvido" | "Atrasado"
}
```

---

## 👥 Perfis de Acesso

| Funcionalidade | 🎒 Aluno | 👔 Funcionário | ⚙️ Admin |
|---|:---:|:---:|:---:|
| Home personalizada | ✅ | ✅ | ✅ |
| Abrir chamado | ✅ | — | — |
| Ver meus chamados | ✅ | — | — |
| Histórico próprio | ✅ | ✅ | ✅ |
| Notificações | ✅ | ✅ | ✅ |
| Atender chamados | — | ✅ | ✅ |
| Atribuir responsáveis | — | — | ✅ |
| Dashboard com gráficos | — | — | ✅ |
| Monitoramento de SLA | — | — | ✅ |
| CRUD de Usuários | — | — | ✅ |
| CRUD de Categorias | — | — | ✅ |
| Controle de Estoque | — | — | ✅ |
| Módulo de Empréstimos | — | — | ✅ |
| Exportação PDF | — | — | ✅ |

---

## 🧪 Tecnologias Utilizadas

| Tecnologia | Versão | Uso |
|---|---|---|
| **Python** | 3.9+ | Linguagem principal |
| **Streamlit** | 1.x | Framework web e UI |
| **Pandas** | 2.x | Manipulação de dados para tabelas |
| **Plotly / Plotly Express** | 5.x | Gráficos interativos no dashboard |
| **ReportLab** | 4.x | Geração de relatórios em PDF |

---

## 📁 Estrutura do Repositório

```
unichamados/
│
├── app.py          # Aplicação completa (arquivo único)
└── README.md       # Este arquivo
```

> O sistema foi intencionalmente mantido em arquivo único para simplificar
> a execução durante o hackathon. Em produção, recomenda-se separar em módulos
> e substituir `st.session_state` por um banco de dados real (PostgreSQL, SQLite).

---

## 🔭 Próximos Passos (pós-hackathon)

- [ ] Persistência real com SQLite ou PostgreSQL
- [ ] Autenticação segura com hash de senha (bcrypt)
- [ ] Upload de anexos nos chamados
- [ ] Envio de e-mail nas atualizações
- [ ] API REST separada do frontend
- [ ] Deploy na nuvem (Streamlit Cloud, Railway, Render)
- [ ] Testes automatizados (pytest)

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir uma *issue* ou enviar um *pull request*.

```bash
# Fork → Clone → Branch → Commit → Push → Pull Request
git checkout -b feature/minha-melhoria
git commit -m "feat: minha melhoria"
git push origin feature/minha-melhoria
```

---

## 📄 Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.

---

<div align="center">

Feito com ❤️ durante um Hackathon Universitário de 2 dias

**🎓 UniChamados — MVP que virou produto**

</div>