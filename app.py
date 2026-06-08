# =============================================================================
# SISTEMA WEB DE GERENCIAMENTO DE CHAMADOS UNIVERSITÁRIOS
# Desenvolvido para Hackathon com Streamlit + st.session_state (sem banco de dados)
# Para rodar: streamlit run app.py
# =============================================================================

import streamlit as st
import pandas as pd
from datetime import datetime

# =============================================================================
# CONFIGURAÇÃO INICIAL DA PÁGINA
# Define o título, ícone e layout da aba do navegador
# =============================================================================
st.set_page_config(
    page_title="UniChamados – Sistema de Atendimento",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# ESTILOS CSS CUSTOMIZADOS
# Injeta CSS diretamente no Streamlit para dar uma identidade visual ao sistema
# =============================================================================
st.markdown("""
<style>
    /* Importa fonte moderna do Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Cabeçalho principal do sistema */
    .main-header {
        background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #3949ab 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(26, 35, 126, 0.35);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.85;
        font-size: 0.9rem;
    }

    /* Cartões de informação (tickets) */
    .ticket-card {
        background: #ffffff;
        border: 1px solid #e8eaf6;
        border-left: 4px solid #3949ab;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .ticket-card.alta  { border-left-color: #e53935; }
    .ticket-card.media { border-left-color: #fb8c00; }
    .ticket-card.baixa { border-left-color: #43a047; }

    /* Badges de status e prioridade */
    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.3px;
    }
    .badge-aberto        { background: #e3f2fd; color: #1565c0; }
    .badge-em-atendimento { background: #fff3e0; color: #e65100; }
    .badge-resolvido     { background: #e8f5e9; color: #2e7d32; }
    .badge-alta          { background: #ffebee; color: #c62828; }
    .badge-media         { background: #fff8e1; color: #f57f17; }
    .badge-baixa         { background: #f1f8e9; color: #558b2f; }

    /* Seções com título */
    .section-title {
        font-size: 1rem;
        font-weight: 700;
        color: #1a237e;
        border-bottom: 2px solid #e8eaf6;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Mensagem de boas-vindas na sidebar */
    .user-info-box {
        background: #e8eaf6;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 1rem;
        text-align: center;
    }
    .user-info-box .nome { font-weight: 700; font-size: 1rem; color: #1a237e; }
    .user-info-box .tipo { font-size: 0.8rem; color: #5c6bc0; margin-top: 2px; }

    /* Remove margem padrão do Streamlit no topo */
    .block-container { padding-top: 1.5rem; }

    /* Estilo especial para o formulário de login */
    .login-container {
        max-width: 380px;
        margin: 0 auto;
        padding: 2rem;
        background: white;
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(26,35,126,0.12);
        text-align: center;
    }
    .login-container h2 { color: #1a237e; font-size: 1.4rem; margin-bottom: 0.3rem; }
    .login-container p  { color: #7986cb; font-size: 0.85rem; margin-bottom: 1rem; }

    /* Métricas customizadas */
    div[data-testid="metric-container"] {
        background: #ffffff;
        border: 1px solid #e8eaf6;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# DADOS FIXOS (HARDCODED) DE USUÁRIOS E ESTOQUE INICIAL
# Estes são os dados pré-definidos que não mudam. Em produção, viriam do banco.
# =============================================================================

# Dicionário de usuários válidos para login
# Chave: nome de usuário | Valor: dicionário com senha e tipo
USUARIOS_VALIDOS = {
    "aluno":       {"senha": "123", "tipo": "aluno",       "nome_exibicao": "João Aluno"},
    "funcionario": {"senha": "123", "tipo": "funcionario", "nome_exibicao": "Maria Funcionária"},
    "admin":       {"senha": "123", "tipo": "admin",       "nome_exibicao": "Carlos Admin"},
}

# Lista de itens de estoque inicial (simulando tabela do banco de dados)
ESTOQUE_INICIAL = [
    {"id": 1, "item": "Projetor Epson XGA",    "quantidade": 12, "localizacao": "Sala de Recursos – Bloco A", "status": "Disponível"},
    {"id": 2, "item": "Notebook Dell i5",       "quantidade": 25, "localizacao": "Lab. Informática – Bloco B",  "status": "Disponível"},
    {"id": 3, "item": "Cabo HDMI 2m",           "quantidade": 40, "localizacao": "Almoxarifado Central",         "status": "Disponível"},
    {"id": 4, "item": "Adaptador VGA/HDMI",     "quantidade": 8,  "localizacao": "Secretaria Geral",             "status": "Disponível"},
    {"id": 5, "item": "Teclado USB ABNT2",      "quantidade": 15, "localizacao": "Lab. Informática – Bloco C",  "status": "Disponível"},
    {"id": 6, "item": "Mouse USB Ótico",        "quantidade": 18, "localizacao": "Lab. Informática – Bloco C",  "status": "Disponível"},
    {"id": 7, "item": "Extintor CO2 2kg",       "quantidade": 6,  "localizacao": "Corredores – Todos os Blocos","status": "Em Uso"},
    {"id": 8, "item": "Lousa Digital Interativa","quantidade": 3, "localizacao": "Auditório Principal",          "status": "Disponível"},
]

# =============================================================================
# INICIALIZAÇÃO DO SESSION STATE
# O st.session_state funciona como memória temporária da sessão do navegador.
# Aqui criamos as "tabelas" do nosso banco de dados em memória.
# =============================================================================
def inicializar_session_state():
    """
    Garante que todas as variáveis necessárias existam no session_state.
    Esta função é chamada no início de cada re-execução do script (a cada interação).
    """
    # Controle de autenticação
    if "logado" not in st.session_state:
        st.session_state.logado = False
    if "usuario_atual" not in st.session_state:
        st.session_state.usuario_atual = None

    # Tabela principal de chamados – lista de dicionários, um por chamado
    # Esta estrutura imita as colunas de uma tabela SQL
    if "chamados" not in st.session_state:
        st.session_state.chamados = [
            # Dados de exemplo pré-carregados para facilitar a demonstração
            {
                "id": 1,
                "titulo": "Projetor com defeito na Sala 203",
                "descricao": "O projetor da sala 203 não está conectando via HDMI.",
                "categoria": "T.I.",
                "prioridade": "Alta",
                "status": "Aberto",
                "autor": "aluno",
                "atendente": None,
                "resposta": "",
                "data_abertura": "08/06/2025 08:15",
            },
            {
                "id": 2,
                "titulo": "Solicitação de histórico escolar",
                "descricao": "Preciso do histórico escolar atualizado para processo seletivo.",
                "categoria": "Acadêmico",
                "prioridade": "Média",
                "status": "Em Atendimento",
                "autor": "aluno",
                "atendente": "funcionario",
                "resposta": "Documento sendo processado pelo setor de registros.",
                "data_abertura": "07/06/2025 14:30",
            },
            {
                "id": 3,
                "titulo": "Vazamento na torneira do banheiro do Bloco A",
                "descricao": "Torneira com vazamento constante causando desperdício de água.",
                "categoria": "Estrutura",
                "prioridade": "Baixa",
                "status": "Resolvido",
                "autor": "aluno",
                "atendente": "funcionario",
                "resposta": "Equipe de manutenção realizou o reparo no dia 06/06.",
                "data_abertura": "05/06/2025 10:00",
            },
        ]

    # Contador de IDs para novos chamados (sempre incrementa, nunca repete)
    if "proximo_id_chamado" not in st.session_state:
        st.session_state.proximo_id_chamado = 4  # Começa do 4 pois já há 3 de exemplo

    # Tabela de estoque – inicializa com os dados fixos definidos acima
    if "estoque" not in st.session_state:
        st.session_state.estoque = ESTOQUE_INICIAL.copy()


# =============================================================================
# FUNÇÕES AUXILIARES
# Pequenas funções reutilizáveis que evitam repetição de código
# =============================================================================

def fazer_login(usuario: str, senha: str) -> bool:
    """
    Verifica as credenciais e atualiza o session_state se válidas.
    Retorna True se login bem-sucedido, False caso contrário.
    """
    if usuario in USUARIOS_VALIDOS and USUARIOS_VALIDOS[usuario]["senha"] == senha:
        st.session_state.logado = True
        st.session_state.usuario_atual = {
            "username": usuario,
            "tipo": USUARIOS_VALIDOS[usuario]["tipo"],
            "nome": USUARIOS_VALIDOS[usuario]["nome_exibicao"],
        }
        return True
    return False


def fazer_logout():
    """
    Limpa os dados de autenticação do session_state (não apaga os chamados).
    """
    st.session_state.logado = False
    st.session_state.usuario_atual = None


def abrir_chamado(titulo: str, descricao: str, categoria: str, prioridade: str, autor: str):
    """
    Cria um novo chamado e adiciona à lista de chamados no session_state.
    O ID é gerado automaticamente e a data/hora é registrada no momento da abertura.
    """
    novo_chamado = {
        "id":            st.session_state.proximo_id_chamado,
        "titulo":        titulo,
        "descricao":     descricao,
        "categoria":     categoria,
        "prioridade":    prioridade,
        "status":        "Aberto",
        "autor":         autor,
        "atendente":     None,
        "resposta":      "",
        "data_abertura": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }
    st.session_state.chamados.append(novo_chamado)
    st.session_state.proximo_id_chamado += 1  # Incrementa o contador para o próximo chamado


def atualizar_chamado(chamado_id: int, novo_status: str, resposta: str, atendente: str):
    """
    Busca um chamado pelo ID e atualiza seu status, resposta e atendente responsável.
    Percorre a lista até encontrar o chamado com o ID correspondente.
    """
    for chamado in st.session_state.chamados:
        if chamado["id"] == chamado_id:
            chamado["status"]    = novo_status
            chamado["resposta"]  = resposta
            chamado["atendente"] = atendente
            break  # Para o loop assim que o chamado for encontrado


def get_badge_status(status: str) -> str:
    """
    Retorna o HTML de um badge colorido baseado no status do chamado.
    """
    mapa = {
        "Aberto":          "aberto",
        "Em Atendimento":  "em-atendimento",
        "Resolvido":       "resolvido",
    }
    classe = mapa.get(status, "aberto")
    return f'<span class="badge badge-{classe}">{status}</span>'


def get_badge_prioridade(prioridade: str) -> str:
    """
    Retorna o HTML de um badge colorido baseado na prioridade do chamado.
    """
    mapa = {"Alta": "alta", "Média": "media", "Baixa": "baixa"}
    classe = mapa.get(prioridade, "baixa")
    return f'<span class="badge badge-{classe}">{prioridade}</span>'


def get_icone_categoria(categoria: str) -> str:
    """
    Retorna um emoji representando a categoria do chamado.
    """
    icons = {"Acadêmico": "📚", "T.I.": "💻", "Estrutura": "🔧"}
    return icons.get(categoria, "📋")


# =============================================================================
# COMPONENTE: BARRA LATERAL (SIDEBAR)
# Contém o formulário de login e, após autenticado, dados do usuário e logout
# =============================================================================
def renderizar_sidebar():
    """
    Renderiza o conteúdo da barra lateral. Se o usuário não está logado,
    exibe o formulário de login. Se está logado, exibe informações do usuário.
    """
    with st.sidebar:
        # Logo e título do sistema
        st.markdown("## 🎓 UniChamados")
        st.markdown("*Sistema de Atendimento Universitário*")
        st.divider()

        if not st.session_state.logado:
            # --- FORMULÁRIO DE LOGIN ---
            st.markdown("### 🔐 Acesso ao Sistema")
            st.caption("Use as credenciais de demonstração abaixo:")

            # Caixa de ajuda com credenciais de demo
            with st.expander("👁️ Ver credenciais de teste"):
                st.code("Aluno:       aluno / 123\nFuncionário: funcionario / 123\nAdmin:       admin / 123")

            # Campos do formulário de login
            usuario_input = st.text_input("Usuário", placeholder="Digite seu usuário", key="login_user")
            senha_input   = st.text_input("Senha",   placeholder="Digite sua senha",  key="login_pass", type="password")

            # Botão de login
            if st.button("Entrar →", type="primary", use_container_width=True):
                if fazer_login(usuario_input, senha_input):
                    st.success("Login realizado com sucesso!")
                    st.rerun()  # Recarrega a página para mostrar o painel correto
                else:
                    st.error("❌ Usuário ou senha incorretos.")

        else:
            # --- INFORMAÇÕES DO USUÁRIO LOGADO ---
            usuario = st.session_state.usuario_atual
            tipo_icon = {"aluno": "🎒", "funcionario": "👔", "admin": "⚙️"}
            tipo_label = {"aluno": "Aluno", "funcionario": "Funcionário", "admin": "Administrador"}

            # Caixa com nome e tipo do usuário
            st.markdown(f"""
            <div class="user-info-box">
                <div style="font-size:2rem">{tipo_icon.get(usuario['tipo'], '👤')}</div>
                <div class="nome">{usuario['nome']}</div>
                <div class="tipo">{tipo_label.get(usuario['tipo'], usuario['tipo'])}</div>
            </div>
            """, unsafe_allow_html=True)

            st.divider()

            # Exibe métricas resumidas na sidebar
            total = len(st.session_state.chamados)
            abertos = sum(1 for c in st.session_state.chamados if c["status"] == "Aberto")
            em_atend = sum(1 for c in st.session_state.chamados if c["status"] == "Em Atendimento")
            resolvidos = sum(1 for c in st.session_state.chamados if c["status"] == "Resolvido")

            st.markdown("**📊 Resumo Geral**")
            col1, col2 = st.columns(2)
            col1.metric("Total",    total)
            col2.metric("Abertos",  abertos)
            col1.metric("Andamento", em_atend)
            col2.metric("Resolvidos", resolvidos)

            st.divider()

            # Botão de logout
            if st.button("🚪 Sair do sistema", use_container_width=True):
                fazer_logout()
                st.rerun()  # Recarrega para exibir tela de login


# =============================================================================
# COMPONENTE: DASHBOARD DE MÉTRICAS (topo da página principal)
# Exibe cards visuais com contadores rápidos de chamados
# =============================================================================
def renderizar_dashboard_metricas():
    """
    Exibe uma linha com st.metric para cada status de chamado.
    Estes números refletem o estado atual do session_state em tempo real.
    """
    chamados = st.session_state.chamados

    # Calcula os totais por status e categoria
    total     = len(chamados)
    abertos   = sum(1 for c in chamados if c["status"] == "Aberto")
    em_atend  = sum(1 for c in chamados if c["status"] == "Em Atendimento")
    resolvidos = sum(1 for c in chamados if c["status"] == "Resolvido")
    ti        = sum(1 for c in chamados if c["categoria"] == "T.I.")
    academico = sum(1 for c in chamados if c["categoria"] == "Acadêmico")
    estrutura = sum(1 for c in chamados if c["categoria"] == "Estrutura")

    # Layout em 7 colunas para as métricas
    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
    c1.metric("📋 Total",        total)
    c2.metric("🔴 Abertos",      abertos,   delta=f"{abertos} pendentes",  delta_color="inverse")
    c3.metric("🟠 Em Atendimento", em_atend)
    c4.metric("✅ Resolvidos",   resolvidos, delta=f"{resolvidos} concluídos")
    c5.metric("💻 T.I.",         ti)
    c6.metric("📚 Acadêmico",    academico)
    c7.metric("🔧 Estrutura",    estrutura)


# =============================================================================
# PAINEL DO ALUNO
# Permite abrir chamados e visualizar os seus chamados existentes
# =============================================================================
def renderizar_painel_aluno():
    """
    Renderiza o painel exclusivo para usuários do tipo 'aluno'.
    """
    usuario_atual = st.session_state.usuario_atual["username"]

    # --- ABA 1: Abrir Novo Chamado | ABA 2: Meus Chamados ---
    aba1, aba2 = st.tabs(["➕  Abrir Novo Chamado", "📋  Meus Chamados"])

    with aba1:
        st.markdown('<div class="section-title">Formulário de Abertura de Chamado</div>', unsafe_allow_html=True)

        # Formulário com campos para criar um novo chamado
        # st.form agrupa os campos e só processa quando o botão de submit é clicado
        with st.form("form_novo_chamado", clear_on_submit=True):
            titulo    = st.text_input("📌 Título do Chamado *",
                                       placeholder="Ex: Projetor com defeito na Sala 204")

            descricao = st.text_area("📝 Descrição detalhada *",
                                      placeholder="Descreva o problema com o máximo de detalhes possível...",
                                      height=120)

            col_a, col_b = st.columns(2)
            with col_a:
                # Selectbox: usuário escolhe entre as categorias disponíveis
                categoria = st.selectbox("🗂️ Categoria *",
                                          ["Acadêmico", "T.I.", "Estrutura"],
                                          help="Selecione a área responsável pelo atendimento")
            with col_b:
                # Radio button horizontal para escolher a prioridade
                prioridade = st.radio("⚡ Prioridade *",
                                       ["Baixa", "Média", "Alta"],
                                       horizontal=True,
                                       help="Alta = urgente, Baixa = pode aguardar")

            # Botão de envio do formulário
            enviado = st.form_submit_button("📤 Enviar Chamado", type="primary", use_container_width=True)

            if enviado:
                # Validação básica: campos obrigatórios não podem estar vazios
                if not titulo.strip() or not descricao.strip():
                    st.error("⚠️ Por favor, preencha todos os campos obrigatórios (*)")
                else:
                    # Chama a função que cria e salva o chamado no session_state
                    abrir_chamado(titulo.strip(), descricao.strip(), categoria, prioridade, usuario_atual)
                    st.success(f"✅ Chamado #{st.session_state.proximo_id_chamado - 1} aberto com sucesso! Acompanhe na aba 'Meus Chamados'.")
                    st.balloons()  # Easter egg visual do Streamlit 🎈

    with aba2:
        st.markdown('<div class="section-title">Meus Chamados Abertos</div>', unsafe_allow_html=True)

        # Filtra apenas os chamados do aluno logado
        meus_chamados = [c for c in st.session_state.chamados if c["autor"] == usuario_atual]

        if not meus_chamados:
            # Mensagem de estado vazio
            st.info("📭 Você ainda não abriu nenhum chamado. Use a aba ao lado para criar o primeiro!")
        else:
            # Exibe cada chamado como um card HTML estilizado
            for chamado in reversed(meus_chamados):  # Os mais recentes aparecem primeiro
                prioridade_lower = chamado["prioridade"].lower().replace("é", "e")
                st.markdown(f"""
                <div class="ticket-card {prioridade_lower}">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <div>
                            <strong style="font-size:1rem">
                                {get_icone_categoria(chamado["categoria"])} #{chamado["id"]} – {chamado["titulo"]}
                            </strong>
                            <div style="color:#666; font-size:0.82rem; margin-top:4px">{chamado["descricao"][:120]}{"..." if len(chamado["descricao"]) > 120 else ""}</div>
                        </div>
                        <div style="text-align:right; flex-shrink:0; margin-left:1rem">
                            {get_badge_status(chamado["status"])}
                            <br>
                            {get_badge_prioridade(chamado["prioridade"])}
                        </div>
                    </div>
                    <div style="margin-top:0.6rem; font-size:0.8rem; color:#888">
                        📂 {chamado["categoria"]} &nbsp;|&nbsp; 🕐 Aberto em {chamado["data_abertura"]}
                        {f' &nbsp;|&nbsp; 💬 <em>{chamado["resposta"][:60]}{"..." if len(chamado["resposta"]) > 60 else ""}</em>' if chamado["resposta"] else ""}
                    </div>
                </div>
                """, unsafe_allow_html=True)


# =============================================================================
# PAINEL DO FUNCIONÁRIO / ATENDENTE
# Visualiza chamados pendentes e pode atualizar status e resposta
# =============================================================================
def renderizar_painel_funcionario():
    """
    Renderiza o painel exclusivo para usuários do tipo 'funcionario'.
    """
    usuario_atual = st.session_state.usuario_atual["username"]

    aba1, aba2 = st.tabs(["📋  Chamados Pendentes", "🔍  Buscar Chamado por ID"])

    with aba1:
        st.markdown('<div class="section-title">Chamados em Aberto e Em Atendimento</div>', unsafe_allow_html=True)

        # Filtra apenas chamados que precisam de ação (exclui os resolvidos)
        pendentes = [c for c in st.session_state.chamados if c["status"] in ["Aberto", "Em Atendimento"]]

        if not pendentes:
            st.success("🎉 Ótimo! Não há chamados pendentes no momento.")
        else:
            # Exibe os chamados pendentes em cards
            for chamado in pendentes:
                prioridade_lower = chamado["prioridade"].lower().replace("é", "e")
                with st.container():
                    st.markdown(f"""
                    <div class="ticket-card {prioridade_lower}">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                            <div>
                                <strong>{get_icone_categoria(chamado["categoria"])} #{chamado["id"]} – {chamado["titulo"]}</strong>
                                <div style="color:#555; font-size:0.85rem; margin-top:5px">{chamado["descricao"]}</div>
                            </div>
                            <div style="text-align:right; margin-left:1rem; flex-shrink:0">
                                {get_badge_status(chamado["status"])} {get_badge_prioridade(chamado["prioridade"])}
                            </div>
                        </div>
                        <div style="font-size:0.8rem; color:#888; margin-top:0.5rem">
                            👤 Aluno: <strong>{chamado["autor"]}</strong> &nbsp;|&nbsp; 🕐 {chamado["data_abertura"]}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # Botão inline para atualizar este chamado diretamente do card
                    with st.expander(f"✏️ Atualizar Chamado #{chamado['id']}"):
                        col1, col2 = st.columns([1, 2])
                        with col1:
                            novo_status = st.selectbox(
                                "Novo Status",
                                ["Aberto", "Em Atendimento", "Resolvido"],
                                index=["Aberto", "Em Atendimento", "Resolvido"].index(chamado["status"]),
                                key=f"status_{chamado['id']}"
                            )
                        with col2:
                            nova_resposta = st.text_input(
                                "Resposta / Observação",
                                value=chamado.get("resposta", ""),
                                placeholder="Informe o aluno sobre o andamento...",
                                key=f"resp_{chamado['id']}"
                            )

                        if st.button(f"💾 Salvar Atualização – Chamado #{chamado['id']}", key=f"btn_{chamado['id']}"):
                            # Chama a função de atualização com os novos dados
                            atualizar_chamado(chamado["id"], novo_status, nova_resposta, usuario_atual)
                            st.success(f"✅ Chamado #{chamado['id']} atualizado para '{novo_status}'!")
                            st.rerun()  # Recarrega para refletir a mudança

    with aba2:
        st.markdown('<div class="section-title">Localizar Chamado por Número</div>', unsafe_allow_html=True)

        # Campo numérico para buscar por ID específico
        id_busca = st.number_input("Digite o ID do chamado", min_value=1, step=1, value=1)

        chamado_encontrado = next((c for c in st.session_state.chamados if c["id"] == id_busca), None)

        if chamado_encontrado:
            # Exibe todos os detalhes do chamado encontrado
            st.markdown(f"""
            <div class="ticket-card">
                <strong style="font-size:1.1rem">#{chamado_encontrado["id"]} – {chamado_encontrado["titulo"]}</strong>
                <hr style="margin:0.5rem 0; border-color:#e8eaf6">
                <p>{chamado_encontrado["descricao"]}</p>
                <div style="display:flex; gap:0.5rem; flex-wrap:wrap">
                    {get_badge_status(chamado_encontrado["status"])}
                    {get_badge_prioridade(chamado_encontrado["prioridade"])}
                    <span class="badge" style="background:#e8eaf6;color:#1a237e">{chamado_encontrado["categoria"]}</span>
                </div>
                <div style="font-size:0.82rem; color:#777; margin-top:0.6rem">
                    👤 Aluno: {chamado_encontrado["autor"]} &nbsp;|&nbsp; 🕐 {chamado_encontrado["data_abertura"]}
                    {"&nbsp;|&nbsp; 🧑‍💼 Atendente: " + chamado_encontrado["atendente"] if chamado_encontrado["atendente"] else ""}
                </div>
                {"<div style='margin-top:0.5rem; font-size:0.85rem; color:#333'><strong>💬 Resposta:</strong> " + chamado_encontrado["resposta"] + "</div>" if chamado_encontrado["resposta"] else ""}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning(f"⚠️ Nenhum chamado encontrado com o ID #{id_busca}.")


# =============================================================================
# PAINEL DO ADMINISTRADOR
# Visão total do sistema: todos os chamados e controle de estoque
# =============================================================================
def renderizar_painel_admin():
    """
    Renderiza o painel exclusivo para usuários do tipo 'admin'.
    Exibe todos os dados do sistema em formato de tabela para análise.
    """
    aba1, aba2, aba3 = st.tabs(["📊  Visão Geral dos Chamados", "📦  Controle de Estoque", "🛠️  Gerenciar Chamados"])

    with aba1:
        st.markdown('<div class="section-title">Todos os Chamados do Sistema</div>', unsafe_allow_html=True)

        # Filtros em linha para o admin poder segmentar a visualização
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            filtro_status = st.multiselect(
                "Filtrar por Status",
                ["Aberto", "Em Atendimento", "Resolvido"],
                default=["Aberto", "Em Atendimento", "Resolvido"]
            )
        with col_f2:
            filtro_categoria = st.multiselect(
                "Filtrar por Categoria",
                ["Acadêmico", "T.I.", "Estrutura"],
                default=["Acadêmico", "T.I.", "Estrutura"]
            )
        with col_f3:
            filtro_prioridade = st.multiselect(
                "Filtrar por Prioridade",
                ["Alta", "Média", "Baixa"],
                default=["Alta", "Média", "Baixa"]
            )

        # Aplica os filtros à lista de chamados
        chamados_filtrados = [
            c for c in st.session_state.chamados
            if c["status"] in filtro_status
            and c["categoria"] in filtro_categoria
            and c["prioridade"] in filtro_prioridade
        ]

        if chamados_filtrados:
            # Converte para DataFrame do Pandas para exibição em tabela formatada
            df = pd.DataFrame([{
                "ID":          c["id"],
                "Título":      c["titulo"],
                "Categoria":   c["categoria"],
                "Prioridade":  c["prioridade"],
                "Status":      c["status"],
                "Aluno":       c["autor"],
                "Atendente":   c["atendente"] or "—",
                "Abertura":    c["data_abertura"],
            } for c in chamados_filtrados])

            # Exibe a tabela com Streamlit (interativa por padrão)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID":        st.column_config.NumberColumn(width="small"),
                    "Título":    st.column_config.TextColumn(width="large"),
                    "Status":    st.column_config.TextColumn(width="medium"),
                    "Prioridade":st.column_config.TextColumn(width="small"),
                }
            )
            st.caption(f"Exibindo {len(chamados_filtrados)} de {len(st.session_state.chamados)} chamados totais.")
        else:
            st.info("🔍 Nenhum chamado corresponde aos filtros selecionados.")

    with aba2:
        st.markdown('<div class="section-title">Inventário de Equipamentos e Materiais</div>', unsafe_allow_html=True)

        # Converte o estoque para DataFrame para exibição
        df_estoque = pd.DataFrame(st.session_state.estoque)
        df_estoque = df_estoque.rename(columns={
            "id": "ID", "item": "Item", "quantidade": "Qtd",
            "localizacao": "Localização", "status": "Status"
        })

        # Exibe tabela do estoque
        st.dataframe(df_estoque[["ID", "Item", "Qtd", "Localização", "Status"]],
                     use_container_width=True, hide_index=True)

        st.divider()

        # Formulário para adicionar novo item ao estoque
        st.markdown("**➕ Adicionar Item ao Estoque**")
        with st.form("form_estoque"):
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                novo_item = st.text_input("Nome do item", placeholder="Ex: Teclado sem fio")
            with col2:
                nova_qtd  = st.number_input("Quantidade", min_value=0, step=1, value=1)
            with col3:
                novo_local = st.text_input("Localização", placeholder="Ex: Almoxarifado B")

            if st.form_submit_button("💾 Adicionar ao Estoque", type="primary"):
                if novo_item.strip():
                    novo_id = max(e["id"] for e in st.session_state.estoque) + 1
                    st.session_state.estoque.append({
                        "id": novo_id, "item": novo_item.strip(),
                        "quantidade": nova_qtd, "localizacao": novo_local.strip(), "status": "Disponível"
                    })
                    st.success(f"✅ '{novo_item}' adicionado ao estoque!")
                    st.rerun()
                else:
                    st.error("⚠️ O nome do item é obrigatório.")

    with aba3:
        st.markdown('<div class="section-title">Gerenciar Qualquer Chamado</div>', unsafe_allow_html=True)
        st.info("ℹ️ Como administrador, você pode alterar o status de qualquer chamado do sistema.")

        # Monta lista de opções de chamados para o selectbox
        opcoes_chamados = {f"#{c['id']} – {c['titulo']} [{c['status']}]": c["id"]
                           for c in st.session_state.chamados}

        if opcoes_chamados:
            chamado_sel_label = st.selectbox("Selecione o chamado", list(opcoes_chamados.keys()))
            chamado_id_sel    = opcoes_chamados[chamado_sel_label]

            # Busca os dados atuais do chamado selecionado
            chamado_sel = next(c for c in st.session_state.chamados if c["id"] == chamado_id_sel)

            col1, col2 = st.columns([1, 2])
            with col1:
                status_admin = st.selectbox(
                    "Alterar Status",
                    ["Aberto", "Em Atendimento", "Resolvido"],
                    index=["Aberto", "Em Atendimento", "Resolvido"].index(chamado_sel["status"])
                )
            with col2:
                resposta_admin = st.text_input("Resposta / Observação", value=chamado_sel.get("resposta", ""))

            if st.button("💾 Salvar Alterações (Admin)", type="primary"):
                atualizar_chamado(chamado_id_sel, status_admin, resposta_admin, "admin")
                st.success(f"✅ Chamado #{chamado_id_sel} atualizado com sucesso!")
                st.rerun()
        else:
            st.warning("Não há chamados no sistema ainda.")


# =============================================================================
# PÁGINA DE LOGIN (Exibida quando o usuário não está autenticado)
# =============================================================================
def renderizar_pagina_login():
    """
    Renderiza uma tela de apresentação quando o usuário não está logado.
    Orienta o usuário a usar a sidebar para fazer login.
    """
    st.markdown("""
    <div class="main-header">
        <h1>🎓 UniChamados</h1>
        <p>Sistema de Gerenciamento de Chamados Universitários · Versão MVP Hackathon</p>
    </div>
    """, unsafe_allow_html=True)

    # Layout em colunas para centralizar o conteúdo de apresentação
    _, col_center, _ = st.columns([1, 2, 1])
    with col_center:
        st.markdown("""
        <div style="text-align:center; padding: 3rem 2rem;">
            <div style="font-size:4rem">🏫</div>
            <h2 style="color:#1a237e; margin-top:0.5rem">Bem-vindo ao UniChamados</h2>
            <p style="color:#666; font-size:1rem; line-height:1.6">
                Plataforma unificada para abertura, acompanhamento e resolução de
                chamados acadêmicos, de T.I. e de infraestrutura da universidade.
            </p>
            <div style="background:#f5f5f5; border-radius:10px; padding:1.2rem; margin-top:1.5rem; text-align:left">
                <strong style="color:#1a237e">👈 Para acessar:</strong>
                <ol style="margin:0.5rem 0 0 1rem; color:#444; font-size:0.9rem">
                    <li>Abra o painel <strong>lateral esquerdo</strong> (clique na seta ›)</li>
                    <li>Expanda <strong>"Ver credenciais de teste"</strong></li>
                    <li>Digite usuário e senha e clique em <strong>Entrar</strong></li>
                </ol>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Cards de recursos do sistema
    st.divider()
    st.markdown("### ✨ Funcionalidades do Sistema")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div style="background:white; border:1px solid #e8eaf6; border-radius:10px; padding:1.2rem; text-align:center">
            <div style="font-size:2.5rem">🎒</div>
            <strong style="color:#1a237e">Aluno</strong>
            <p style="font-size:0.85rem; color:#666; margin-top:0.5rem">Abre chamados, define prioridade e acompanha o status em tempo real.</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div style="background:white; border:1px solid #e8eaf6; border-radius:10px; padding:1.2rem; text-align:center">
            <div style="font-size:2.5rem">👔</div>
            <strong style="color:#1a237e">Funcionário</strong>
            <p style="font-size:0.85rem; color:#666; margin-top:0.5rem">Visualiza, atende e atualiza o status dos chamados pendentes.</p>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div style="background:white; border:1px solid #e8eaf6; border-radius:10px; padding:1.2rem; text-align:center">
            <div style="font-size:2.5rem">⚙️</div>
            <strong style="color:#1a237e">Administrador</strong>
            <p style="font-size:0.85rem; color:#666; margin-top:0.5rem">Gerencia todos os chamados e controla o inventário de equipamentos.</p>
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# FUNÇÃO PRINCIPAL – ORQUESTRADOR DO APP
# É aqui que tudo começa. O Streamlit executa este script do início ao fim
# a cada interação do usuário.
# =============================================================================
def main():
    """
    Função principal que orquestra toda a aplicação.
    Determina qual tela exibir baseado no estado de autenticação.
    """
    # Passo 1: Garante que o session_state está inicializado
    inicializar_session_state()

    # Passo 2: Sempre renderiza a sidebar (ela muda conforme o estado de login)
    renderizar_sidebar()

    # Passo 3: Decide o que mostrar na área principal da página
    if not st.session_state.logado:
        # Usuário não autenticado → tela de apresentação/login
        renderizar_pagina_login()
    else:
        # Usuário autenticado → exibe o painel correspondente ao seu tipo
        usuario = st.session_state.usuario_atual
        tipo    = usuario["tipo"]
        tipo_label = {"aluno": "Aluno", "funcionario": "Funcionário", "admin": "Administrador"}
        tipo_icon  = {"aluno": "🎒",    "funcionario": "👔",           "admin": "⚙️"}

        # Cabeçalho personalizado com o nome do usuário
        st.markdown(f"""
        <div class="main-header">
            <h1>{tipo_icon[tipo]} UniChamados — Painel do {tipo_label[tipo]}</h1>
            <p>Bem-vindo(a), <strong>{usuario['nome']}</strong> · Sistema de Atendimento Universitário</p>
        </div>
        """, unsafe_allow_html=True)

        # Dashboard de métricas – exibido para todos os tipos de usuário
        renderizar_dashboard_metricas()
        st.divider()

        # Renderiza o painel específico conforme o tipo de usuário
        if tipo == "aluno":
            renderizar_painel_aluno()
        elif tipo == "funcionario":
            renderizar_painel_funcionario()
        elif tipo == "admin":
            renderizar_painel_admin()


# =============================================================================
# PONTO DE ENTRADA DO SCRIPT
# Quando rodamos `streamlit run app.py`, o Python executa este bloco.
# =============================================================================
if __name__ == "__main__":
    main()