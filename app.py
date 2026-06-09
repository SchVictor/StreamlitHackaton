# =============================================================================
# UNICHAMADOS – SISTEMA DE GERENCIAMENTO DE CHAMADOS UNIVERSITÁRIOS
# Versão 2.0 – Hackathon Edition | Streamlit + st.session_state
# Comando para rodar: streamlit run app.py
# Dependências: pip install streamlit pandas plotly reportlab
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# =============================================================================
# CONFIGURAÇÃO INICIAL DA PÁGINA
# Define título, ícone, layout e estado inicial da sidebar
# =============================================================================
st.set_page_config(
    page_title="UniChamados – Sistema de Atendimento",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# ESTILOS CSS CUSTOMIZADOS
# Injeta CSS no Streamlit para manter a identidade visual do sistema
# Inclui novos estilos para badges extras, timeline, notificações e SLA
# =============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Cabeçalho principal ── */
    .main-header {
        background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #3949ab 100%);
        padding: 1.5rem 2rem; border-radius: 12px; color: white;
        margin-bottom: 1.5rem; box-shadow: 0 4px 20px rgba(26,35,126,0.35);
    }
    .main-header h1 { margin:0; font-size:1.8rem; font-weight:700; letter-spacing:-0.5px; }
    .main-header p  { margin:0.3rem 0 0 0; opacity:0.85; font-size:0.9rem; }

    /* ── Cards de ticket ── */
    .ticket-card {
        background:#fff; border:1px solid #e8eaf6; border-left:4px solid #3949ab;
        border-radius:8px; padding:1rem 1.2rem; margin-bottom:0.75rem;
        box-shadow:0 1px 4px rgba(0,0,0,0.06);
    }
    .ticket-card.alta  { border-left-color: #e53935; }
    .ticket-card.media { border-left-color: #fb8c00; }
    .ticket-card.baixa { border-left-color: #43a047; }

    /* ── Badges de status ── */
    .badge {
        display:inline-block; padding:2px 10px; border-radius:20px;
        font-size:0.75rem; font-weight:600; letter-spacing:0.3px;
    }
    .badge-aberto           { background:#e3f2fd; color:#1565c0; }
    .badge-em-analise       { background:#f3e5f5; color:#6a1b9a; }
    .badge-em-atendimento   { background:#fff3e0; color:#e65100; }
    .badge-resolvido        { background:#e8f5e9; color:#2e7d32; }
    .badge-cancelado        { background:#fafafa; color:#616161; border:1px solid #ccc; }
    .badge-alta             { background:#ffebee; color:#c62828; }
    .badge-media            { background:#fff8e1; color:#f57f17; }
    .badge-baixa            { background:#f1f8e9; color:#558b2f; }

    /* ── Seções com título ── */
    .section-title {
        font-size:1rem; font-weight:700; color:#1a237e;
        border-bottom:2px solid #e8eaf6; padding-bottom:0.5rem;
        margin-bottom:1rem; text-transform:uppercase; letter-spacing:0.5px;
    }

    /* ── Caixa de usuário logado na sidebar ── */
    .user-info-box {
        background:#e8eaf6; border-radius:8px; padding:0.8rem 1rem;
        margin-bottom:1rem; text-align:center;
    }
    .user-info-box .nome { font-weight:700; font-size:1rem; color:#1a237e; }
    .user-info-box .tipo { font-size:0.8rem; color:#5c6bc0; margin-top:2px; }

    /* ── Métricas ── */
    .block-container { padding-top:1.5rem; }
    div[data-testid="metric-container"] {
        background:#fff; border:1px solid #e8eaf6; border-radius:10px;
        padding:0.8rem 1rem; box-shadow:0 1px 4px rgba(0,0,0,0.05);
    }

    /* ── SLA – indicadores coloridos ── */
    .sla-verde   { color:#2e7d32; font-weight:600; }
    .sla-amarelo { color:#f57f17; font-weight:600; }
    .sla-vermelho{ color:#c62828; font-weight:600; }

    /* ── Timeline de histórico ── */
    .timeline-item {
        border-left: 3px solid #3949ab; padding: 0.5rem 1rem;
        margin-bottom: 0.6rem; position: relative; background:#f8f9ff;
        border-radius: 0 8px 8px 0;
    }
    .timeline-item .tl-data  { font-size:0.75rem; color:#888; }
    .timeline-item .tl-resp  { font-size:0.8rem;  color:#3949ab; font-weight:600; }
    .timeline-item .tl-msg   { font-size:0.88rem; color:#333; margin-top:3px; }

    /* ── Sino de notificações ── */
    .notif-badge {
        background:#e53935; color:white; border-radius:50%;
        font-size:0.65rem; font-weight:700; padding:1px 5px;
        vertical-align:top; margin-left:2px;
    }
    .notif-item {
        background:#fff; border:1px solid #e8eaf6; border-radius:8px;
        padding:0.7rem 1rem; margin-bottom:0.5rem;
        font-size:0.85rem; color:#333;
    }
    .notif-item.nao-lida { border-left:3px solid #3949ab; background:#f5f7ff; }

    /* ── Card de home ── */
    .home-card {
        background:#fff; border:1px solid #e8eaf6; border-radius:12px;
        padding:1.2rem 1.4rem; box-shadow:0 2px 8px rgba(26,35,126,0.07);
        margin-bottom:1rem;
    }
    .home-card h4 { margin:0 0 0.4rem 0; color:#1a237e; font-size:1rem; }
    .home-card p  { margin:0; color:#555; font-size:0.85rem; line-height:1.5; }

    /* ── Ranking ── */
    .rank-item {
        display:flex; align-items:center; gap:0.8rem;
        padding:0.6rem 1rem; border-radius:8px;
        margin-bottom:0.5rem; background:#f8f9ff;
    }
    .rank-medal { font-size:1.4rem; }
    .rank-nome  { font-weight:600; color:#1a237e; flex:1; }
    .rank-qtd   { background:#3949ab; color:white; border-radius:20px;
                  padding:2px 12px; font-size:0.82rem; font-weight:700; }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# CONSTANTES DO SISTEMA
# Listas centralizadas para facilitar manutenção e consistência
# =============================================================================

# Todos os status possíveis para um chamado
TODOS_STATUS = ["Aberto", "Em Análise", "Em Atendimento", "Resolvido", "Cancelado"]

# Prioridades disponíveis
TODAS_PRIORIDADES = ["Baixa", "Média", "Alta"]

# SLA em horas por prioridade (tempo máximo de resolução esperado)
SLA_HORAS = {"Alta": 4, "Média": 24, "Baixa": 72}

# Usuários hardcoded iniciais (base de fallback antes do cadastro dinâmico)
USUARIOS_HARDCODED = {
    "aluno":       {"senha": "123", "tipo": "aluno",       "nome_exibicao": "João Aluno",       "email": "aluno@uni.edu",       "matricula": "2021001"},
    "funcionario": {"senha": "123", "tipo": "funcionario", "nome_exibicao": "Maria Funcionária","email": "func@uni.edu",        "matricula": "F2019042"},
    "admin":       {"senha": "123", "tipo": "admin",       "nome_exibicao": "Carlos Admin",     "email": "admin@uni.edu",       "matricula": "ADM001"},
}

# Estoque de itens inicial para demonstração
ESTOQUE_INICIAL = [
    {"id":1,"item":"Projetor Epson XGA",     "quantidade":12,"localizacao":"Sala de Recursos – Bloco A","status":"Disponível","observacao":""},
    {"id":2,"item":"Notebook Dell i5",        "quantidade":25,"localizacao":"Lab. Informática – Bloco B", "status":"Disponível","observacao":""},
    {"id":3,"item":"Cabo HDMI 2m",            "quantidade":40,"localizacao":"Almoxarifado Central",        "status":"Disponível","observacao":""},
    {"id":4,"item":"Adaptador VGA/HDMI",      "quantidade":8, "localizacao":"Secretaria Geral",            "status":"Disponível","observacao":""},
    {"id":5,"item":"Teclado USB ABNT2",       "quantidade":15,"localizacao":"Lab. Informática – Bloco C", "status":"Disponível","observacao":""},
    {"id":6,"item":"Mouse USB Ótico",         "quantidade":18,"localizacao":"Lab. Informática – Bloco C", "status":"Disponível","observacao":""},
    {"id":7,"item":"Extintor CO2 2kg",        "quantidade":6, "localizacao":"Corredores – Todos os Blocos","status":"Em Uso",   "observacao":"Verificação semestral em agosto."},
    {"id":8,"item":"Lousa Digital Interativa","quantidade":3, "localizacao":"Auditório Principal",         "status":"Disponível","observacao":""},
]

# =============================================================================
# INICIALIZAÇÃO DO SESSION STATE
# Cria todas as "tabelas" em memória antes de qualquer interação.
# Cada bloco `if X not in st.session_state` garante que o dado só é criado
# uma vez, na primeira execução, e persiste enquanto a aba estiver aberta.
# =============================================================================
def inicializar_session_state():
    # ── Autenticação ──
    if "logado"        not in st.session_state: st.session_state.logado = False
    if "usuario_atual" not in st.session_state: st.session_state.usuario_atual = None
    # Controla qual seção do menu está ativa (Home por padrão)
    if "pagina_atual"  not in st.session_state: st.session_state.pagina_atual = "home"

    # ── Tabela de usuários dinâmicos (admin pode cadastrar novos) ──
    # Espelha a estrutura dos hardcoded para que login funcione dos dois pools
    if "usuarios" not in st.session_state:
        st.session_state.usuarios = [
            {"id":1,"nome":"João Aluno",      "email":"aluno@uni.edu",  "senha":"123","tipo":"aluno",       "matricula":"2021001"},
            {"id":2,"nome":"Maria Funcionária","email":"func@uni.edu",   "senha":"123","tipo":"funcionario","matricula":"F2019042"},
            {"id":3,"nome":"Carlos Admin",    "email":"admin@uni.edu",  "senha":"123","tipo":"admin",       "matricula":"ADM001"},
        ]
    if "proximo_id_usuario" not in st.session_state:
        st.session_state.proximo_id_usuario = 4

    # ── Tabela de categorias (admin pode criar/editar/remover) ──
    if "categorias" not in st.session_state:
        st.session_state.categorias = [
            {"id":1,"nome":"Acadêmico"},
            {"id":2,"nome":"T.I."},
            {"id":3,"nome":"Estrutura"},
            {"id":4,"nome":"Financeiro"},
            {"id":5,"nome":"Biblioteca"},
        ]
    if "proximo_id_categoria" not in st.session_state:
        st.session_state.proximo_id_categoria = 6

    # ── Tabela de chamados ──
    if "chamados" not in st.session_state:
        st.session_state.chamados = [
            {"id":1,"titulo":"Projetor com defeito na Sala 203","descricao":"O projetor da sala 203 não está conectando via HDMI.",
             "categoria":"T.I.","prioridade":"Alta","status":"Aberto","autor":"aluno","responsavel":None,
             "resposta":"","data_abertura":"08/06/2025 08:15"},
            {"id":2,"titulo":"Solicitação de histórico escolar","descricao":"Preciso do histórico escolar atualizado para processo seletivo.",
             "categoria":"Acadêmico","prioridade":"Média","status":"Em Atendimento","autor":"aluno","responsavel":"funcionario",
             "resposta":"Documento sendo processado pelo setor de registros.","data_abertura":"07/06/2025 14:30"},
            {"id":3,"titulo":"Vazamento na torneira do banheiro do Bloco A","descricao":"Torneira com vazamento constante causando desperdício de água.",
             "categoria":"Estrutura","prioridade":"Baixa","status":"Resolvido","autor":"aluno","responsavel":"funcionario",
             "resposta":"Equipe de manutenção realizou o reparo no dia 06/06.","data_abertura":"05/06/2025 10:00"},
            {"id":4,"titulo":"Acesso negado ao sistema de matrícula","descricao":"Não consigo acessar o portal de matrículas.",
             "categoria":"T.I.","prioridade":"Alta","status":"Em Análise","autor":"aluno","responsavel":None,
             "resposta":"","data_abertura":"08/06/2026 07:00"},
        ]
    if "proximo_id_chamado" not in st.session_state:
        st.session_state.proximo_id_chamado = 5

    # ── Histórico de atendimentos (imutável – nunca apagar entradas) ──
    if "historico_atendimentos" not in st.session_state:
        st.session_state.historico_atendimentos = [
            {"chamado_id":2,"status":"Em Atendimento","mensagem":"Documento sendo processado pelo setor de registros.",
             "data":"07/06/2025 16:00","responsavel":"funcionario"},
            {"chamado_id":3,"status":"Em Atendimento","mensagem":"Encaminhado para equipe de manutenção predial.",
             "data":"05/06/2025 11:00","responsavel":"funcionario"},
            {"chamado_id":3,"status":"Resolvido","mensagem":"Equipe de manutenção realizou o reparo no dia 06/06.",
             "data":"06/06/2025 15:30","responsavel":"funcionario"},
        ]

    # ── Notificações ──
    if "notificacoes" not in st.session_state:
        st.session_state.notificacoes = [
            {"id":1,"usuario":"aluno","mensagem":"Seu chamado #2 teve o status atualizado para 'Em Atendimento'.","data":"07/06/2025 16:00","lida":False},
            {"id":2,"usuario":"aluno","mensagem":"Seu chamado #3 foi Resolvido! Confira o histórico.","data":"06/06/2025 15:30","lida":False},
        ]
    if "proximo_id_notif" not in st.session_state:
        st.session_state.proximo_id_notif = 3

    # ── Estoque ──
    if "estoque" not in st.session_state:
        st.session_state.estoque = ESTOQUE_INICIAL.copy()
    if "proximo_id_estoque" not in st.session_state:
        st.session_state.proximo_id_estoque = len(ESTOQUE_INICIAL) + 1

    # ── Empréstimos de equipamentos ──
    if "emprestimos" not in st.session_state:
        st.session_state.emprestimos = [
            {"id":1,"equipamento":"Notebook Dell i5","aluno":"aluno","data_retirada":"05/06/2026",
             "data_devolucao_prevista":"08/06/2026","data_devolucao_real":None,"status":"Emprestado"},
        ]
    if "proximo_id_emprestimo" not in st.session_state:
        st.session_state.proximo_id_emprestimo = 2


# =============================================================================
# FUNÇÕES AUXILIARES – HELPERS GERAIS
# =============================================================================

def now_str() -> str:
    """Retorna a data/hora atual formatada para uso nos registros."""
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def get_nome_usuario(username: str) -> str:
    """Busca o nome de exibição de um usuário pelo seu username/email."""
    u = next((u for u in st.session_state.usuarios if u["email"].split("@")[0] == username or u["matricula"] == username), None)
    if u: return u["nome"]
    hc = USUARIOS_HARDCODED.get(username)
    return hc["nome_exibicao"] if hc else username


def get_nomes_funcionarios() -> list:
    """Retorna lista de usernames dos funcionários cadastrados."""
    resultado = []
    for u in st.session_state.usuarios:
        if u["tipo"] == "funcionario":
            resultado.append(u["email"].split("@")[0])
    # Garante que os hardcoded também apareçam
    for k, v in USUARIOS_HARDCODED.items():
        if v["tipo"] == "funcionario" and k not in resultado:
            resultado.append(k)
    return resultado if resultado else ["funcionario"]


def get_nomes_categorias() -> list:
    """Retorna nomes de todas as categorias cadastradas."""
    return [c["nome"] for c in st.session_state.categorias]


# ── Funções de criação de notificações ──
def criar_notificacao(usuario: str, mensagem: str):
    """
    Adiciona uma nova notificação ao session_state para o usuário informado.
    Chamada sempre que um chamado é criado, atualizado ou resolvido.
    """
    st.session_state.notificacoes.append({
        "id":       st.session_state.proximo_id_notif,
        "usuario":  usuario,
        "mensagem": mensagem,
        "data":     now_str(),
        "lida":     False,
    })
    st.session_state.proximo_id_notif += 1


def contar_notifs_nao_lidas(username: str) -> int:
    """Conta quantas notificações não lidas existem para um usuário."""
    return sum(1 for n in st.session_state.notificacoes
               if n["usuario"] == username and not n["lida"])


# ── Funções de chamados ──
def abrir_chamado(titulo: str, descricao: str, categoria: str, prioridade: str, autor: str):
    """
    Cria um novo chamado com todos os campos obrigatórios,
    registra no histórico e gera notificação para o autor.
    """
    cid = st.session_state.proximo_id_chamado
    novo = {
        "id":            cid,
        "titulo":        titulo,
        "descricao":     descricao,
        "categoria":     categoria,
        "prioridade":    prioridade,
        "status":        "Aberto",
        "autor":         autor,
        "responsavel":   None,
        "resposta":      "",
        "data_abertura": now_str(),
    }
    st.session_state.chamados.append(novo)
    st.session_state.proximo_id_chamado += 1

    # Registra primeira entrada no histórico
    registrar_historico(cid, "Aberto", "Chamado aberto pelo solicitante.", autor)
    # Notifica o próprio aluno confirmando abertura
    criar_notificacao(autor, f"Seu chamado #{cid} – '{titulo}' foi aberto com sucesso!")


def atualizar_chamado(chamado_id: int, novo_status: str, resposta: str, responsavel: str):
    """
    Atualiza status, resposta e responsável de um chamado.
    Sempre registra no histórico e dispara notificação para o solicitante.
    Este é o único ponto de mutação de chamados, garantindo rastreabilidade.
    """
    for c in st.session_state.chamados:
        if c["id"] == chamado_id:
            status_anterior = c["status"]
            c["status"]      = novo_status
            c["resposta"]    = resposta
            c["responsavel"] = responsavel
            break

    # Registra no histórico imutável
    registrar_historico(chamado_id, novo_status, resposta, responsavel)

    # Busca o autor do chamado para notificá-lo
    chamado = next((c for c in st.session_state.chamados if c["id"] == chamado_id), None)
    if chamado:
        criar_notificacao(chamado["autor"],
            f"Seu chamado #{chamado_id} foi atualizado para '{novo_status}'." +
            (f" Responsável: {get_nome_usuario(responsavel)}." if responsavel else ""))


def registrar_historico(chamado_id: int, status: str, mensagem: str, responsavel: str):
    """
    Registra uma entrada imutável no histórico de atendimentos.
    Chamada sempre que um chamado é criado ou atualizado.
    """
    st.session_state.historico_atendimentos.append({
        "chamado_id":  chamado_id,
        "status":      status,
        "mensagem":    mensagem if mensagem else "—",
        "data":        now_str(),
        "responsavel": responsavel or "sistema",
    })


def calcular_sla(chamado: dict) -> dict:
    """
    Calcula o status do SLA de um chamado.
    Retorna dicionário com 'status' (verde/amarelo/vermelho), 'label' e 'horas_decorridas'.
    """
    try:
        abertura = datetime.strptime(chamado["data_abertura"], "%d/%m/%Y %H:%M")
    except:
        return {"status": "verde", "label": "—", "horas_decorridas": 0}

    horas_dec = (datetime.now() - abertura).total_seconds() / 3600
    limite    = SLA_HORAS.get(chamado["prioridade"], 72)

    pct = horas_dec / limite
    if pct < 0.7:
        return {"status": "verde",    "label": f"✅ Dentro do prazo ({horas_dec:.1f}h/{limite}h)", "horas_decorridas": horas_dec}
    elif pct < 1.0:
        return {"status": "amarelo",  "label": f"⚠️ Próximo do limite ({horas_dec:.1f}h/{limite}h)", "horas_decorridas": horas_dec}
    else:
        return {"status": "vermelho", "label": f"🔴 Atrasado! ({horas_dec:.1f}h – limite: {limite}h)", "horas_decorridas": horas_dec}


# ── Funções de badge (HTML) ──
def get_badge_status(status: str) -> str:
    """Retorna HTML do badge colorido para um status de chamado."""
    mapa = {
        "Aberto":         "aberto",
        "Em Análise":     "em-analise",
        "Em Atendimento": "em-atendimento",
        "Resolvido":      "resolvido",
        "Cancelado":      "cancelado",
    }
    return f'<span class="badge badge-{mapa.get(status, "aberto")}">{status}</span>'


def get_badge_prioridade(prioridade: str) -> str:
    """Retorna HTML do badge colorido para prioridade."""
    mapa = {"Alta": "alta", "Média": "media", "Baixa": "baixa"}
    return f'<span class="badge badge-{mapa.get(prioridade, "baixa")}">{prioridade}</span>'


def get_icone_categoria(categoria: str) -> str:
    """Retorna emoji representando a categoria."""
    mapa = {"Acadêmico":"📚","T.I.":"💻","Estrutura":"🔧","Financeiro":"💰","Biblioteca":"📖"}
    return mapa.get(categoria, "📋")


# =============================================================================
# EXPORTAÇÃO PDF (ReportLab)
# Gera relatórios profissionais em PDF com métricas e tabela de dados
# =============================================================================
def gerar_pdf_chamados(chamados_lista: list, filtros_desc: str = "") -> bytes:
    """
    Gera PDF completo dos chamados filtrados.
    Retorna bytes prontos para download.
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    # Título
    titulo_style = ParagraphStyle("titulo", fontSize=18, fontName="Helvetica-Bold",
                                  textColor=colors.HexColor("#1a237e"), alignment=TA_CENTER, spaceAfter=6)
    story.append(Paragraph("🎓 UniChamados – Relatório de Chamados", titulo_style))

    sub_style = ParagraphStyle("sub", fontSize=10, textColor=colors.grey, alignment=TA_CENTER, spaceAfter=12)
    story.append(Paragraph(f"Gerado em {now_str()} | {filtros_desc}", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3949ab")))
    story.append(Spacer(1, 0.4*cm))

    # Métricas resumidas
    total = len(chamados_lista)
    abertos   = sum(1 for c in chamados_lista if c["status"] == "Aberto")
    resolvidos= sum(1 for c in chamados_lista if c["status"] == "Resolvido")
    met_data  = [["Total", "Abertos", "Em Análise", "Em Atendimento", "Resolvidos", "Cancelados"],
                 [total,
                  sum(1 for c in chamados_lista if c["status"]=="Aberto"),
                  sum(1 for c in chamados_lista if c["status"]=="Em Análise"),
                  sum(1 for c in chamados_lista if c["status"]=="Em Atendimento"),
                  sum(1 for c in chamados_lista if c["status"]=="Resolvido"),
                  sum(1 for c in chamados_lista if c["status"]=="Cancelado"),
                 ]]
    met_table = Table(met_data, colWidths=[2.8*cm]*6)
    met_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), colors.HexColor("#1a237e")),
        ("TEXTCOLOR",(0,0),(-1,0),  colors.white),
        ("FONTNAME",(0,0),(-1,0),   "Helvetica-Bold"),
        ("ALIGN",(0,0),(-1,-1),     "CENTER"),
        ("FONTSIZE",(0,0),(-1,-1),  9),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#e8eaf6"), colors.white]),
        ("GRID",(0,0),(-1,-1),0.5,  colors.HexColor("#c5cae9")),
        ("TOPPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    story.append(met_table)
    story.append(Spacer(1, 0.5*cm))

    # Tabela de chamados
    header = ["ID","Título","Categoria","Prioridade","Status","Solicitante","Abertura"]
    rows   = [header] + [
        [c["id"], c["titulo"][:35]+"…" if len(c["titulo"])>35 else c["titulo"],
         c["categoria"], c["prioridade"], c["status"],
         get_nome_usuario(c["autor"]), c["data_abertura"]]
        for c in chamados_lista
    ]
    col_widths = [1*cm, 5.5*cm, 2.5*cm, 2*cm, 2.5*cm, 2.5*cm, 2.7*cm]
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), colors.HexColor("#283593")),
        ("TEXTCOLOR",(0,0),(-1,0),  colors.white),
        ("FONTNAME",(0,0),(-1,0),   "Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),  7.5),
        ("ALIGN",(0,0),(-1,-1),     "CENTER"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, colors.HexColor("#f5f7ff")]),
        ("GRID",(0,0),(-1,-1),0.4,  colors.HexColor("#c5cae9")),
        ("TOPPADDING",(0,0),(-1,-1),3),
        ("BOTTOMPADDING",(0,0),(-1,-1),3),
        ("WORDWRAP",(1,1),(1,-1),    "CJK"),
    ]))
    story.append(t)
    doc.build(story)
    return buf.getvalue()


def gerar_pdf_estoque(estoque_lista: list) -> bytes:
    """
    Gera PDF do inventário de equipamentos.
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    titulo_style = ParagraphStyle("t", fontSize=16, fontName="Helvetica-Bold",
                                  textColor=colors.HexColor("#1a237e"), alignment=TA_CENTER, spaceAfter=6)
    story.append(Paragraph("🎓 UniChamados – Relatório de Estoque", titulo_style))
    story.append(Paragraph(f"Gerado em {now_str()}", ParagraphStyle("s", fontSize=9, textColor=colors.grey, alignment=TA_CENTER, spaceAfter=12)))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#3949ab")))
    story.append(Spacer(1, 0.4*cm))

    header = ["ID","Item","Quantidade","Localização","Status","Observação"]
    rows   = [header] + [
        [e["id"], e["item"], e["quantidade"], e["localizacao"][:30], e["status"], e.get("observacao","")[:30]]
        for e in estoque_lista
    ]
    col_widths = [1*cm, 4.5*cm, 2.5*cm, 4*cm, 2.5*cm, 3.5*cm]
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0), colors.HexColor("#283593")),
        ("TEXTCOLOR",(0,0),(-1,0),  colors.white),
        ("FONTNAME",(0,0),(-1,0),   "Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),  8),
        ("ALIGN",(0,0),(-1,-1),     "CENTER"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, colors.HexColor("#f5f7ff")]),
        ("GRID",(0,0),(-1,-1),0.4,  colors.HexColor("#c5cae9")),
        ("TOPPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    story.append(t)
    doc.build(story)
    return buf.getvalue()


# =============================================================================
# COMPONENTE: SIDEBAR
# Exibe login ou perfil do usuário logado com navegação por menu
# =============================================================================
def renderizar_sidebar():
    """
    Barra lateral responsável pelo login e, após autenticado,
    pelo menu de navegação personalizado por perfil.
    """
    with st.sidebar:
        st.markdown("## 🎓 UniChamados")
        st.markdown("*Sistema de Atendimento Universitário*")
        st.divider()

        if not st.session_state.logado:
            # ── Formulário de login ──
            st.markdown("### 🔐 Acesso ao Sistema")
            st.caption("Use as credenciais de demonstração abaixo:")
            with st.expander("👁️ Ver credenciais de teste"):
                st.code("Aluno:       aluno / 123\nFuncionário: funcionario / 123\nAdmin:       admin / 123")

            usuario_input = st.text_input("Usuário", placeholder="Digite seu usuário", key="login_user")
            senha_input   = st.text_input("Senha",   placeholder="Digite sua senha",  key="login_pass", type="password")

            if st.button("Entrar →", type="primary", use_container_width=True):
                if fazer_login(usuario_input, senha_input):
                    st.success("Login realizado!")
                    st.rerun()
                else:
                    st.error("❌ Usuário ou senha incorretos.")
        else:
            usuario = st.session_state.usuario_atual
            tipo    = usuario["tipo"]
            icons   = {"aluno":"🎒","funcionario":"👔","admin":"⚙️"}
            labels  = {"aluno":"Aluno","funcionario":"Funcionário","admin":"Administrador"}

            # ── Caixa de perfil ──
            n_notifs = contar_notifs_nao_lidas(usuario["username"])
            st.markdown(f"""
            <div class="user-info-box">
                <div style="font-size:2rem">{icons.get(tipo,'👤')}</div>
                <div class="nome">{usuario['nome']}</div>
                <div class="tipo">{labels.get(tipo, tipo)}</div>
            </div>
            """, unsafe_allow_html=True)

            # ── Menu de navegação por perfil ──
            st.markdown("**📌 Navegação**")

            # Define quais páginas cada perfil pode acessar
            menus = {
                "aluno":       [("home","🏠 Home"),("abrir_chamado","➕ Abrir Chamado"),
                                ("meus_chamados","📋 Meus Chamados"),("historico_aluno","🕐 Histórico"),
                                ("notificacoes","🔔 Notificações" + (f" ({n_notifs})" if n_notifs else ""))],
                "funcionario": [("home","🏠 Home"),("chamados_atribuidos","📋 Chamados Atribuídos"),
                                ("historico_func","🕐 Histórico de Atendimentos"),
                                ("notificacoes","🔔 Notificações" + (f" ({n_notifs})" if n_notifs else ""))],
                "admin":       [("home","🏠 Home"),("dashboard","📊 Dashboard"),
                                ("chamados_admin","📋 Chamados"),("usuarios","👥 Usuários"),
                                ("categorias","🗂️ Categorias"),("estoque","📦 Estoque"),
                                ("emprestimos","🔄 Empréstimos"),("relatorios","📄 Relatórios")],
            }

            for pagina_id, rotulo in menus.get(tipo, []):
                ativo = st.session_state.pagina_atual == pagina_id
                if st.button(rotulo, key=f"menu_{pagina_id}", use_container_width=True,
                             type="primary" if ativo else "secondary"):
                    st.session_state.pagina_atual = pagina_id
                    st.rerun()

            st.divider()

            # Resumo rápido de métricas na sidebar
            total     = len(st.session_state.chamados)
            abertos   = sum(1 for c in st.session_state.chamados if c["status"] == "Aberto")
            resolvidos= sum(1 for c in st.session_state.chamados if c["status"] == "Resolvido")
            col1, col2 = st.columns(2)
            col1.metric("Total",    total)
            col2.metric("Abertos",  abertos)
            col1.metric("Resolvidos", resolvidos)
            col2.metric("🔔 Notifs", n_notifs)

            st.divider()
            if st.button("🚪 Sair do sistema", use_container_width=True):
                fazer_logout()
                st.rerun()


# =============================================================================
# LOGIN / LOGOUT
# =============================================================================
def fazer_login(usuario_str: str, senha_str: str) -> bool:
    """
    Verifica credenciais nos usuários dinâmicos (session_state.usuarios) e
    nos hardcoded (fallback). Define usuario_atual e navega para Home.
    """
    # Busca primeiro nos usuários cadastrados dinamicamente
    for u in st.session_state.usuarios:
        # Permite login tanto pelo e-mail quanto pela matrícula
        username_key = u["email"].split("@")[0]
        if (usuario_str == username_key or usuario_str == u["matricula"]) and u["senha"] == senha_str:
            st.session_state.logado        = True
            st.session_state.pagina_atual  = "home"
            st.session_state.usuario_atual = {
                "username": username_key,
                "tipo":     u["tipo"],
                "nome":     u["nome"],
                "email":    u["email"],
            }
            return True
    return False


def fazer_logout():
    """Limpa autenticação e navega para a tela de login."""
    st.session_state.logado        = False
    st.session_state.usuario_atual = None
    st.session_state.pagina_atual  = "home"


# =============================================================================
# HEADER PADRÃO
# Exibido no topo de cada página após o login
# =============================================================================
def renderizar_header(titulo: str, subtitulo: str = ""):
    """Renderiza o cabeçalho padrão azul do sistema com título e subtítulo."""
    usuario = st.session_state.usuario_atual
    st.markdown(f"""
    <div class="main-header">
        <h1>{titulo}</h1>
        <p>{subtitulo or f"Bem-vindo(a), <strong>{usuario['nome']}</strong> · Sistema de Atendimento Universitário"}</p>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# DASHBOARD DE MÉTRICAS (topo – exibido em todas as páginas)
# =============================================================================
def renderizar_dashboard_metricas():
    """
    Linha de métricas com contadores de todos os status.
    Reflete em tempo real o estado atual do session_state.chamados.
    """
    ch = st.session_state.chamados
    c1,c2,c3,c4,c5,c6,c7 = st.columns(7)
    c1.metric("📋 Total",         len(ch))
    c2.metric("🔵 Abertos",       sum(1 for c in ch if c["status"]=="Aberto"),       delta_color="inverse")
    c3.metric("🟣 Em Análise",    sum(1 for c in ch if c["status"]=="Em Análise"))
    c4.metric("🟠 Em Atendimento",sum(1 for c in ch if c["status"]=="Em Atendimento"))
    c5.metric("✅ Resolvidos",    sum(1 for c in ch if c["status"]=="Resolvido"))
    c6.metric("⛔ Cancelados",    sum(1 for c in ch if c["status"]=="Cancelado"))
    c7.metric("🔔 Notificações",  contar_notifs_nao_lidas(st.session_state.usuario_atual["username"]))


# =============================================================================
# PÁGINA: HOME (todos os perfis)
# Exibe boas-vindas, últimos chamados relevantes e notificações recentes
# =============================================================================
def pagina_home():
    usuario  = st.session_state.usuario_atual
    tipo     = usuario["tipo"]
    icons    = {"aluno":"🎒","funcionario":"👔","admin":"⚙️"}
    renderizar_header(f"{icons.get(tipo,'👤')} UniChamados — Home",
                      f"Bem-vindo(a) de volta, {usuario['nome']}! Aqui está o resumo do seu dia.")
    renderizar_dashboard_metricas()
    st.divider()

    col_esq, col_dir = st.columns([2, 1])

    with col_esq:
        st.markdown('<div class="section-title">📋 Últimos Chamados</div>', unsafe_allow_html=True)

        # Define quais chamados mostrar conforme o perfil
        if tipo == "aluno":
            lista = [c for c in st.session_state.chamados if c["autor"] == usuario["username"]]
        elif tipo == "funcionario":
            lista = [c for c in st.session_state.chamados
                     if c["responsavel"] == usuario["username"] or c["status"] in ["Aberto","Em Análise"]]
        else:
            lista = st.session_state.chamados

        # Mostra os 5 mais recentes (invertendo a lista)
        for c in reversed(lista[-5:]):
            sla = calcular_sla(c)
            sla_class = f"sla-{sla['status']}"
            st.markdown(f"""
            <div class="ticket-card {c['prioridade'].lower().replace('é','e')}">
                <div style="display:flex;justify-content:space-between;align-items:flex-start">
                    <div>
                        <strong>{get_icone_categoria(c['categoria'])} #{c['id']} – {c['titulo']}</strong>
                        <div style="font-size:0.8rem;color:#666;margin-top:4px">{c['descricao'][:80]}{"…" if len(c['descricao'])>80 else ""}</div>
                    </div>
                    <div style="text-align:right;flex-shrink:0;margin-left:1rem">
                        {get_badge_status(c['status'])} {get_badge_prioridade(c['prioridade'])}
                    </div>
                </div>
                <div style="font-size:0.78rem;color:#888;margin-top:0.4rem">
                    🕐 {c['data_abertura']} &nbsp;|&nbsp; <span class="{sla_class}">{sla['label']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        if not lista:
            st.info("Nenhum chamado encontrado.")

    with col_dir:
        st.markdown('<div class="section-title">🔔 Notificações Recentes</div>', unsafe_allow_html=True)
        minhas_notifs = [n for n in reversed(st.session_state.notificacoes)
                         if n["usuario"] == usuario["username"]][:5]
        if minhas_notifs:
            for n in minhas_notifs:
                classe = "nao-lida" if not n["lida"] else ""
                st.markdown(f"""
                <div class="notif-item {classe}">
                    {"🔵" if not n["lida"] else "⚪"} {n["mensagem"]}
                    <div style="font-size:0.72rem;color:#999;margin-top:3px">{n["data"]}</div>
                </div>
                """, unsafe_allow_html=True)
            if st.button("✅ Marcar todas como lidas", key="home_read_all"):
                for n in st.session_state.notificacoes:
                    if n["usuario"] == usuario["username"]:
                        n["lida"] = True
                st.rerun()
        else:
            st.info("Nenhuma notificação.")

        # Atalhos rápidos por perfil
        st.divider()
        st.markdown("**⚡ Atalhos Rápidos**")
        if tipo == "aluno":
            if st.button("➕ Abrir Novo Chamado", use_container_width=True, type="primary"):
                st.session_state.pagina_atual = "abrir_chamado"; st.rerun()
            if st.button("📋 Meus Chamados", use_container_width=True):
                st.session_state.pagina_atual = "meus_chamados"; st.rerun()
        elif tipo == "funcionario":
            if st.button("📋 Ver Chamados Atribuídos", use_container_width=True, type="primary"):
                st.session_state.pagina_atual = "chamados_atribuidos"; st.rerun()
        elif tipo == "admin":
            if st.button("📊 Ir para Dashboard", use_container_width=True, type="primary"):
                st.session_state.pagina_atual = "dashboard"; st.rerun()
            if st.button("📋 Gerenciar Chamados", use_container_width=True):
                st.session_state.pagina_atual = "chamados_admin"; st.rerun()


# =============================================================================
# PÁGINA: ABRIR CHAMADO (aluno)
# =============================================================================
def pagina_abrir_chamado():
    renderizar_header("➕ Abrir Novo Chamado", "Preencha o formulário para registrar sua solicitação.")
    usuario = st.session_state.usuario_atual["username"]

    with st.form("form_chamado", clear_on_submit=True):
        titulo    = st.text_input("📌 Título *", placeholder="Descreva o problema em poucas palavras")
        descricao = st.text_area("📝 Descrição detalhada *",
                                 placeholder="Forneça o máximo de detalhes: local, horário, equipamentos envolvidos…",
                                 height=130)
        col1, col2 = st.columns(2)
        with col1:
            # As categorias vêm do módulo de categorias (dinâmico)
            categoria  = st.selectbox("🗂️ Categoria *", get_nomes_categorias())
        with col2:
            prioridade = st.radio("⚡ Prioridade *", TODAS_PRIORIDADES, horizontal=True)

        enviado = st.form_submit_button("📤 Enviar Chamado", type="primary", use_container_width=True)
        if enviado:
            if not titulo.strip() or not descricao.strip():
                st.error("⚠️ Preencha todos os campos obrigatórios.")
            else:
                abrir_chamado(titulo.strip(), descricao.strip(), categoria, prioridade, usuario)
                st.success(f"✅ Chamado #{st.session_state.proximo_id_chamado-1} aberto com sucesso!")
                st.balloons()


# =============================================================================
# PÁGINA: MEUS CHAMADOS (aluno)
# =============================================================================
def pagina_meus_chamados():
    renderizar_header("📋 Meus Chamados", "Acompanhe o andamento de todas as suas solicitações.")
    usuario = st.session_state.usuario_atual["username"]

    meus = [c for c in st.session_state.chamados if c["autor"] == usuario]
    if not meus:
        st.info("📭 Você ainda não abriu nenhum chamado."); return

    # Filtro rápido por status
    filtro = st.multiselect("Filtrar por Status", TODOS_STATUS, default=TODOS_STATUS, key="fil_mc")
    meus   = [c for c in meus if c["status"] in filtro]

    for c in reversed(meus):
        sla = calcular_sla(c)
        st.markdown(f"""
        <div class="ticket-card {c['prioridade'].lower().replace('é','e')}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start">
                <strong>{get_icone_categoria(c['categoria'])} #{c['id']} – {c['titulo']}</strong>
                <div>{get_badge_status(c['status'])} {get_badge_prioridade(c['prioridade'])}</div>
            </div>
            <div style="color:#555;font-size:0.85rem;margin-top:5px">{c['descricao']}</div>
            <div style="font-size:0.78rem;color:#888;margin-top:6px">
                📂 {c['categoria']} | 🕐 {c['data_abertura']} | SLA: <span class="sla-{sla['status']}">{sla['label']}</span>
                {"| 🧑‍💼 " + get_nome_usuario(c['responsavel']) if c['responsavel'] else ""}
                {"| 💬 <em>" + c['resposta'][:60] + "…</em>" if c.get('resposta') else ""}
            </div>
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# PÁGINA: HISTÓRICO DO ALUNO
# Exibe todas as movimentações de cada chamado do aluno, com timeline
# =============================================================================
def pagina_historico_aluno():
    renderizar_header("🕐 Histórico dos Meus Chamados",
                      "Todas as movimentações e respostas dos seus chamados.")
    usuario = st.session_state.usuario_atual["username"]
    meus    = [c for c in st.session_state.chamados if c["autor"] == usuario]

    if not meus:
        st.info("Nenhum chamado encontrado."); return

    for c in reversed(meus):
        with st.expander(f"#{c['id']} – {c['titulo']} | {c['status']}", expanded=False):
            col1, col2, col3 = st.columns(3)
            col1.markdown(f"**Categoria:** {c['categoria']}")
            col2.markdown(f"**Prioridade:** {c['prioridade']}")
            col3.markdown(f"**Abertura:** {c['data_abertura']}")

            st.markdown("---")
            st.markdown("**📜 Timeline de Movimentações:**")

            # Filtra o histórico deste chamado específico
            hist = [h for h in st.session_state.historico_atendimentos if h["chamado_id"] == c["id"]]
            if hist:
                for h in hist:
                    st.markdown(f"""
                    <div class="timeline-item">
                        <div class="tl-data">{h['data']}</div>
                        <div class="tl-resp">🧑‍💼 {get_nome_usuario(h['responsavel'])}</div>
                        <div class="tl-msg">{get_badge_status(h['status'])} — {h['mensagem']}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.caption("Nenhuma movimentação registrada.")


# =============================================================================
# PÁGINA: CHAMADOS ATRIBUÍDOS (funcionário)
# =============================================================================
def pagina_chamados_atribuidos():
    renderizar_header("📋 Chamados Atribuídos",
                      "Gerencie os chamados sob sua responsabilidade.")
    usuario = st.session_state.usuario_atual["username"]

    # Exibe chamados atribuídos ao funcionário ou sem responsável definido
    pendentes = [c for c in st.session_state.chamados
                 if c["responsavel"] == usuario or
                 (c["responsavel"] is None and c["status"] not in ["Resolvido","Cancelado"])]

    # Filtros avançados
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1: filtro_s = st.multiselect("Status", TODOS_STATUS, default=["Aberto","Em Análise","Em Atendimento"])
    with col_f2: filtro_c = st.multiselect("Categoria", get_nomes_categorias(), default=get_nomes_categorias())
    with col_f3: filtro_p = st.multiselect("Prioridade", TODAS_PRIORIDADES, default=TODAS_PRIORIDADES)

    pendentes = [c for c in pendentes if c["status"] in filtro_s and c["categoria"] in filtro_c and c["prioridade"] in filtro_p]

    if not pendentes:
        st.success("🎉 Nenhum chamado pendente com os filtros selecionados."); return

    for c in pendentes:
        sla = calcular_sla(c)
        prioridade_lower = c['prioridade'].lower().replace('é','e')
        st.markdown(f"""
        <div class="ticket-card {prioridade_lower}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start">
                <strong>{get_icone_categoria(c['categoria'])} #{c['id']} – {c['titulo']}</strong>
                <div>{get_badge_status(c['status'])} {get_badge_prioridade(c['prioridade'])}</div>
            </div>
            <div style="color:#555;font-size:0.85rem;margin-top:5px">{c['descricao']}</div>
            <div style="font-size:0.78rem;color:#888;margin-top:5px">
                👤 {get_nome_usuario(c['autor'])} | 🕐 {c['data_abertura']} | SLA: <span class="sla-{sla['status']}">{sla['label']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander(f"✏️ Atualizar Chamado #{c['id']}"):
            col1, col2 = st.columns([1, 2])
            with col1:
                novo_status = st.selectbox("Novo Status", TODOS_STATUS,
                    index=TODOS_STATUS.index(c["status"]) if c["status"] in TODOS_STATUS else 0,
                    key=f"fs_{c['id']}")
            with col2:
                nova_resp = st.text_input("Resposta / Observação",
                    value=c.get("resposta",""), key=f"fr_{c['id']}")
            if st.button(f"💾 Salvar – #{c['id']}", key=f"fb_{c['id']}", type="primary"):
                atualizar_chamado(c["id"], novo_status, nova_resp, usuario)
                st.success(f"✅ Chamado #{c['id']} atualizado!")
                st.rerun()


# =============================================================================
# PÁGINA: HISTÓRICO DE ATENDIMENTOS (funcionário)
# =============================================================================
def pagina_historico_func():
    renderizar_header("🕐 Histórico de Atendimentos",
                      "Consulte todas as movimentações registradas no sistema.")

    hist = st.session_state.historico_atendimentos
    if not hist:
        st.info("Nenhum atendimento registrado ainda."); return

    # Filtro por chamado
    ids_chamados = sorted(set(h["chamado_id"] for h in hist))
    sel_id = st.selectbox("Filtrar por ID de Chamado (0 = todos)", [0]+ids_chamados)
    filtrado = hist if sel_id == 0 else [h for h in hist if h["chamado_id"] == sel_id]

    for h in reversed(filtrado):
        chamado_ref = next((c for c in st.session_state.chamados if c["id"] == h["chamado_id"]), None)
        titulo_ref  = chamado_ref["titulo"] if chamado_ref else "Chamado removido"
        st.markdown(f"""
        <div class="timeline-item">
            <div class="tl-data">Chamado #{h['chamado_id']} – {titulo_ref} | {h['data']}</div>
            <div class="tl-resp">🧑‍💼 {get_nome_usuario(h['responsavel'])}</div>
            <div class="tl-msg">{get_badge_status(h['status'])} — {h['mensagem']}</div>
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# PÁGINA: NOTIFICAÇÕES (todos os perfis)
# =============================================================================
def pagina_notificacoes():
    renderizar_header("🔔 Notificações", "Acompanhe as atualizações relevantes para você.")
    usuario = st.session_state.usuario_atual["username"]

    minhas = [n for n in reversed(st.session_state.notificacoes) if n["usuario"] == usuario]
    n_nao_lidas = sum(1 for n in minhas if not n["lida"])

    col1, col2 = st.columns([3,1])
    with col1:
        st.markdown(f"**{len(minhas)} notificações** | {n_nao_lidas} não lidas")
    with col2:
        if st.button("✅ Marcar todas como lidas", use_container_width=True):
            for n in st.session_state.notificacoes:
                if n["usuario"] == usuario: n["lida"] = True
            st.rerun()

    st.divider()
    if not minhas:
        st.info("📭 Nenhuma notificação disponível."); return

    for n in minhas:
        classe = "nao-lida" if not n["lida"] else ""
        icone  = "🔵" if not n["lida"] else "⚪"
        st.markdown(f"""
        <div class="notif-item {classe}">
            {icone} <strong>{n['mensagem']}</strong>
            <div style="font-size:0.75rem;color:#999;margin-top:4px">{n['data']}</div>
        </div>
        """, unsafe_allow_html=True)
        # Botão para marcar individualmente como lida
        if not n["lida"]:
            if st.button(f"Marcar como lida #{n['id']}", key=f"lida_{n['id']}"):
                for notif in st.session_state.notificacoes:
                    if notif["id"] == n["id"]: notif["lida"] = True
                st.rerun()


# =============================================================================
# PÁGINA: DASHBOARD COM GRÁFICOS PLOTLY (admin)
# =============================================================================
def pagina_dashboard():
    renderizar_header("📊 Dashboard Analítico",
                      "Visão geral completa do sistema com gráficos em tempo real.")
    renderizar_dashboard_metricas()
    st.divider()

    chamados = st.session_state.chamados
    if not chamados:
        st.info("Sem dados para exibir ainda."); return

    df = pd.DataFrame(chamados)

    col1, col2 = st.columns(2)

    with col1:
        # ── Gráfico: Chamados por Status ──
        contagem_status = df["status"].value_counts().reset_index()
        contagem_status.columns = ["Status","Quantidade"]
        cores_status = {
            "Aberto":"#1565c0","Em Análise":"#6a1b9a","Em Atendimento":"#e65100",
            "Resolvido":"#2e7d32","Cancelado":"#616161"
        }
        fig_status = px.pie(contagem_status, values="Quantidade", names="Status",
                            title="🔵 Chamados por Status",
                            color="Status", color_discrete_map=cores_status,
                            hole=0.45)
        fig_status.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                 font=dict(family="Inter"), legend=dict(orientation="h"))
        st.plotly_chart(fig_status, use_container_width=True)

    with col2:
        # ── Gráfico: Chamados por Categoria ──
        contagem_cat = df["categoria"].value_counts().reset_index()
        contagem_cat.columns = ["Categoria","Quantidade"]
        fig_cat = px.bar(contagem_cat, x="Categoria", y="Quantidade",
                         title="🗂️ Chamados por Categoria",
                         color="Quantidade", color_continuous_scale="Blues",
                         text="Quantidade")
        fig_cat.update_layout(paper_bgcolor="rgba(0,0,0,0)", showlegend=False,
                               font=dict(family="Inter"), coloraxis_showscale=False)
        fig_cat.update_traces(textposition="outside")
        st.plotly_chart(fig_cat, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        # ── Gráfico: Chamados por Prioridade ──
        contagem_prio = df["prioridade"].value_counts().reset_index()
        contagem_prio.columns = ["Prioridade","Quantidade"]
        cores_prio = {"Alta":"#c62828","Média":"#f57f17","Baixa":"#558b2f"}
        fig_prio = px.bar(contagem_prio, x="Prioridade", y="Quantidade",
                          title="⚡ Chamados por Prioridade",
                          color="Prioridade", color_discrete_map=cores_prio, text="Quantidade")
        fig_prio.update_layout(paper_bgcolor="rgba(0,0,0,0)", showlegend=False, font=dict(family="Inter"))
        fig_prio.update_traces(textposition="outside")
        st.plotly_chart(fig_prio, use_container_width=True)

    with col4:
        # ── Ranking de Categorias ──
        st.markdown("### 🏆 Ranking de Categorias")
        st.caption("Categorias com maior volume de chamados")
        rank = df["categoria"].value_counts().reset_index()
        rank.columns = ["nome","qtd"]
        medals = ["🥇","🥈","🥉","4️⃣","5️⃣"]
        for i, row in rank.iterrows():
            medal = medals[i] if i < len(medals) else f"{i+1}º"
            pct   = int(row["qtd"] / len(chamados) * 100)
            st.markdown(f"""
            <div class="rank-item">
                <span class="rank-medal">{medal}</span>
                <span class="rank-nome">{row['nome']}</span>
                <span class="rank-qtd">{row['qtd']} ({pct}%)</span>
            </div>
            """, unsafe_allow_html=True)

    # ── SLA – Tabela de Alertas ──
    st.divider()
    st.markdown('<div class="section-title">⏱️ Monitoramento de SLA</div>', unsafe_allow_html=True)
    abertos_ativos = [c for c in chamados if c["status"] not in ["Resolvido","Cancelado"]]
    if abertos_ativos:
        sla_rows = []
        for c in abertos_ativos:
            sla = calcular_sla(c)
            sla_rows.append({
                "ID": c["id"], "Título": c["titulo"][:40], "Prioridade": c["prioridade"],
                "Status": c["status"], "SLA": sla["label"], "Horas": round(sla["horas_decorridas"],1)
            })
        df_sla = pd.DataFrame(sla_rows)
        st.dataframe(df_sla, use_container_width=True, hide_index=True)
    else:
        st.success("✅ Todos os chamados foram resolvidos ou cancelados!")


# =============================================================================
# PÁGINA: CHAMADOS (admin) – filtros avançados + gerenciamento + atribuição
# =============================================================================
def pagina_chamados_admin():
    renderizar_header("📋 Gerenciamento de Chamados",
                      "Visualize, filtre, atribua responsáveis e atualize qualquer chamado.")

    # ── Filtros Avançados ──
    with st.expander("🔎 Filtros Avançados", expanded=True):
        col1,col2,col3 = st.columns(3)
        with col1:
            f_status  = st.multiselect("Status",    TODOS_STATUS,           default=TODOS_STATUS,           key="fa_s")
            f_categ   = st.multiselect("Categoria", get_nomes_categorias(), default=get_nomes_categorias(), key="fa_c")
        with col2:
            f_prio    = st.multiselect("Prioridade",TODAS_PRIORIDADES,      default=TODAS_PRIORIDADES,       key="fa_p")
            f_autor   = st.text_input("Solicitante (username)",             key="fa_a")
        with col3:
            f_resp    = st.text_input("Responsável (username)",             key="fa_r")
            col_d1, col_d2 = st.columns(2)
            with col_d1: f_data_ini = st.date_input("De",  value=None, key="fa_di")
            with col_d2: f_data_fim = st.date_input("Até", value=None, key="fa_df")

    # Aplica todos os filtros em conjunto
    resultado = []
    for c in st.session_state.chamados:
        if c["status"]    not in f_status:    continue
        if c["categoria"] not in f_categ:     continue
        if c["prioridade"]not in f_prio:      continue
        if f_autor and f_autor.lower() not in c["autor"].lower(): continue
        if f_resp  and (not c["responsavel"] or f_resp.lower() not in c["responsavel"].lower()): continue
        # Filtro por período
        if f_data_ini or f_data_fim:
            try:
                dt_abertura = datetime.strptime(c["data_abertura"], "%d/%m/%Y %H:%M").date()
                if f_data_ini and dt_abertura < f_data_ini: continue
                if f_data_fim and dt_abertura > f_data_fim: continue
            except: pass
        resultado.append(c)

    st.caption(f"Exibindo {len(resultado)} de {len(st.session_state.chamados)} chamados.")

    if resultado:
        # Exibe tabela resumida
        df_r = pd.DataFrame([{
            "ID":c["id"],"Título":c["titulo"],"Categoria":c["categoria"],
            "Prioridade":c["prioridade"],"Status":c["status"],
            "Solicitante":get_nome_usuario(c["autor"]),
            "Responsável":get_nome_usuario(c["responsavel"]) if c["responsavel"] else "—",
            "Abertura":c["data_abertura"]
        } for c in resultado])
        st.dataframe(df_r, use_container_width=True, hide_index=True)

    st.divider()

    # ── Gerenciar chamado individual ──
    st.markdown('<div class="section-title">🛠️ Atualizar / Atribuir Chamado</div>', unsafe_allow_html=True)
    opcoes = {f"#{c['id']} – {c['titulo']} [{c['status']}]": c["id"] for c in st.session_state.chamados}
    if opcoes:
        sel_label = st.selectbox("Selecione o chamado", list(opcoes.keys()), key="adm_sel_ch")
        sel_id    = opcoes[sel_label]
        c_sel     = next(c for c in st.session_state.chamados if c["id"] == sel_id)

        col1, col2, col3 = st.columns(3)
        with col1:
            novo_status = st.selectbox("Novo Status", TODOS_STATUS,
                index=TODOS_STATUS.index(c_sel["status"]) if c_sel["status"] in TODOS_STATUS else 0,
                key="adm_status")
        with col2:
            # Lista de funcionários para atribuição
            funcs = get_nomes_funcionarios()
            idx_resp = funcs.index(c_sel["responsavel"]) if c_sel["responsavel"] in funcs else 0
            novo_resp = st.selectbox("Responsável", funcs, index=idx_resp, key="adm_resp")
        with col3:
            nova_obs  = st.text_input("Observação / Resposta", value=c_sel.get("resposta",""), key="adm_obs")

        if st.button("💾 Salvar Alterações", type="primary", key="adm_save"):
            atualizar_chamado(sel_id, novo_status, nova_obs, novo_resp)
            st.success(f"✅ Chamado #{sel_id} atualizado!")
            st.rerun()
    else:
        st.warning("Nenhum chamado cadastrado.")


# =============================================================================
# PÁGINA: USUÁRIOS (admin) – CRUD completo
# =============================================================================
def pagina_usuarios():
    renderizar_header("👥 Gerenciamento de Usuários",
                      "Cadastre, edite e remova usuários do sistema.")

    aba1, aba2 = st.tabs(["📋 Lista de Usuários", "➕ Novo Usuário"])

    with aba1:
        st.markdown('<div class="section-title">Usuários Cadastrados</div>', unsafe_allow_html=True)

        # Filtros
        col1, col2, col3 = st.columns(3)
        with col1: f_nome = st.text_input("Buscar por nome",      key="uf_nome")
        with col2: f_tipo = st.multiselect("Tipo", ["aluno","funcionario","admin"],
                                            default=["aluno","funcionario","admin"], key="uf_tipo")
        with col3: f_matr = st.text_input("Buscar por matrícula", key="uf_matr")

        lista_u = [u for u in st.session_state.usuarios
                   if (not f_nome or f_nome.lower() in u["nome"].lower())
                   and u["tipo"] in f_tipo
                   and (not f_matr or f_matr.lower() in u["matricula"].lower())]

        if lista_u:
            df_u = pd.DataFrame([{
                "ID":u["id"],"Nome":u["nome"],"E-mail":u["email"],
                "Tipo":u["tipo"],"Matrícula":u["matricula"]
            } for u in lista_u])
            st.dataframe(df_u, use_container_width=True, hide_index=True)

            st.divider()
            st.markdown("**✏️ Editar ou Excluir Usuário**")
            opcoes_u = {f"{u['nome']} ({u['email']})": u["id"] for u in lista_u}
            sel_u_label = st.selectbox("Selecionar usuário", list(opcoes_u.keys()), key="sel_user_edit")
            sel_u_id    = opcoes_u[sel_u_label]
            u_edit      = next(u for u in st.session_state.usuarios if u["id"] == sel_u_id)

            with st.form("form_editar_usuario"):
                col_a, col_b = st.columns(2)
                with col_a:
                    e_nome  = st.text_input("Nome completo", value=u_edit["nome"])
                    e_email = st.text_input("E-mail",        value=u_edit["email"])
                    e_senha = st.text_input("Nova senha (deixe em branco para manter)", type="password")
                with col_b:
                    e_tipo  = st.selectbox("Tipo", ["aluno","funcionario","admin"],
                                           index=["aluno","funcionario","admin"].index(u_edit["tipo"]))
                    e_matr  = st.text_input("Matrícula / ID Funcional", value=u_edit["matricula"])

                col_save, col_del = st.columns(2)
                salvar   = col_save.form_submit_button("💾 Salvar Edição",  type="primary")
                excluir  = col_del.form_submit_button("🗑️ Excluir Usuário")

                if salvar:
                    for u in st.session_state.usuarios:
                        if u["id"] == sel_u_id:
                            u["nome"]      = e_nome.strip() or u["nome"]
                            u["email"]     = e_email.strip() or u["email"]
                            u["tipo"]      = e_tipo
                            u["matricula"] = e_matr.strip() or u["matricula"]
                            if e_senha.strip(): u["senha"] = e_senha.strip()
                    st.success("✅ Usuário atualizado!")
                    st.rerun()

                if excluir:
                    st.session_state.usuarios = [u for u in st.session_state.usuarios if u["id"] != sel_u_id]
                    st.warning(f"🗑️ Usuário '{u_edit['nome']}' removido.")
                    st.rerun()
        else:
            st.info("Nenhum usuário encontrado com os filtros aplicados.")

    with aba2:
        st.markdown('<div class="section-title">Cadastrar Novo Usuário</div>', unsafe_allow_html=True)
        with st.form("form_novo_usuario", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                n_nome  = st.text_input("Nome completo *")
                n_email = st.text_input("E-mail *")
                n_senha = st.text_input("Senha *", type="password")
            with col2:
                n_tipo  = st.selectbox("Tipo de usuário *", ["aluno","funcionario","admin"])
                n_matr  = st.text_input("Matrícula / ID Funcional *")

            if st.form_submit_button("➕ Cadastrar Usuário", type="primary"):
                if not all([n_nome, n_email, n_senha, n_matr]):
                    st.error("⚠️ Preencha todos os campos obrigatórios.")
                elif any(u["email"] == n_email for u in st.session_state.usuarios):
                    st.error("⚠️ E-mail já cadastrado.")
                else:
                    st.session_state.usuarios.append({
                        "id":       st.session_state.proximo_id_usuario,
                        "nome":     n_nome.strip(),
                        "email":    n_email.strip(),
                        "senha":    n_senha,
                        "tipo":     n_tipo,
                        "matricula":n_matr.strip(),
                    })
                    st.session_state.proximo_id_usuario += 1
                    st.success(f"✅ Usuário '{n_nome}' cadastrado com sucesso!")
                    st.rerun()


# =============================================================================
# PÁGINA: CATEGORIAS (admin) – CRUD + impacto automático nos chamados
# =============================================================================
def pagina_categorias():
    renderizar_header("🗂️ Gerenciamento de Categorias",
                      "As categorias cadastradas aqui alimentam automaticamente os formulários.")

    aba1, aba2 = st.tabs(["📋 Categorias Atuais", "➕ Nova Categoria"])

    with aba1:
        st.markdown('<div class="section-title">Categorias Cadastradas</div>', unsafe_allow_html=True)
        for cat in st.session_state.categorias:
            n_chamados = sum(1 for c in st.session_state.chamados if c["categoria"] == cat["nome"])
            col1, col2, col3 = st.columns([3,1,1])
            with col1: st.markdown(f"**{get_icone_categoria(cat['nome'])} {cat['nome']}** — {n_chamados} chamado(s)")
            with col2:
                novo_nome = st.text_input("", value=cat["nome"], key=f"cat_edit_{cat['id']}", label_visibility="collapsed")
            with col3:
                col_s, col_d = st.columns(2)
                if col_s.button("💾", key=f"cat_save_{cat['id']}", help="Salvar"):
                    for c in st.session_state.categorias:
                        if c["id"] == cat["id"]: c["nome"] = novo_nome.strip()
                    st.rerun()
                if col_d.button("🗑️", key=f"cat_del_{cat['id']}", help="Remover"):
                    if n_chamados > 0:
                        st.error(f"⚠️ Não é possível remover: existem {n_chamados} chamado(s) nesta categoria.")
                    else:
                        st.session_state.categorias = [c for c in st.session_state.categorias if c["id"] != cat["id"]]
                        st.rerun()

    with aba2:
        st.markdown('<div class="section-title">Adicionar Nova Categoria</div>', unsafe_allow_html=True)
        with st.form("form_cat", clear_on_submit=True):
            nome_cat = st.text_input("Nome da categoria *", placeholder="Ex: Recursos Humanos")
            if st.form_submit_button("➕ Adicionar", type="primary"):
                if not nome_cat.strip():
                    st.error("⚠️ Nome obrigatório.")
                elif any(c["nome"].lower() == nome_cat.lower() for c in st.session_state.categorias):
                    st.error("⚠️ Categoria já existe.")
                else:
                    st.session_state.categorias.append({
                        "id":  st.session_state.proximo_id_categoria,
                        "nome": nome_cat.strip()
                    })
                    st.session_state.proximo_id_categoria += 1
                    st.success(f"✅ Categoria '{nome_cat}' criada!")
                    st.rerun()


# =============================================================================
# PÁGINA: ESTOQUE (admin) – com campo observação e edição inline
# =============================================================================
def pagina_estoque():
    renderizar_header("📦 Controle de Estoque",
                      "Gerencie o inventário de equipamentos e materiais da universidade.")

    aba1, aba2 = st.tabs(["📋 Inventário", "➕ Adicionar Item"])

    with aba1:
        st.markdown('<div class="section-title">Inventário Atual</div>', unsafe_allow_html=True)

        df_est = pd.DataFrame(st.session_state.estoque)
        df_show = df_est.rename(columns={
            "id":"ID","item":"Item","quantidade":"Qtd",
            "localizacao":"Localização","status":"Status","observacao":"Observação"
        })
        st.dataframe(df_show[["ID","Item","Qtd","Localização","Status","Observação"]],
                     use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("**✏️ Editar Item do Estoque**")
        if st.session_state.estoque:
            opcoes_est = {f"{e['item']} (ID {e['id']})": e["id"] for e in st.session_state.estoque}
            sel_est    = st.selectbox("Selecionar item", list(opcoes_est.keys()), key="sel_est_edit")
            e_id       = opcoes_est[sel_est]
            e_item     = next(e for e in st.session_state.estoque if e["id"] == e_id)

            with st.form("form_editar_estoque"):
                col1, col2 = st.columns(2)
                with col1:
                    e_nome  = st.text_input("Nome do item",  value=e_item["item"])
                    e_qtd   = st.number_input("Quantidade",  value=e_item["quantidade"], min_value=0)
                with col2:
                    e_local = st.text_input("Localização",   value=e_item["localizacao"])
                    e_stat  = st.selectbox("Status",["Disponível","Em Uso","Manutenção","Indisponível"],
                                           index=["Disponível","Em Uso","Manutenção","Indisponível"].index(e_item["status"]) if e_item["status"] in ["Disponível","Em Uso","Manutenção","Indisponível"] else 0)
                e_obs = st.text_area("Observação", value=e_item.get("observacao",""), height=80)
                col_s, col_d = st.columns(2)
                if col_s.form_submit_button("💾 Salvar", type="primary"):
                    for e in st.session_state.estoque:
                        if e["id"] == e_id:
                            e["item"]        = e_nome.strip()
                            e["quantidade"]  = e_qtd
                            e["localizacao"] = e_local.strip()
                            e["status"]      = e_stat
                            e["observacao"]  = e_obs.strip()
                    st.success("✅ Item atualizado!")
                    st.rerun()
                if col_d.form_submit_button("🗑️ Excluir Item"):
                    st.session_state.estoque = [e for e in st.session_state.estoque if e["id"] != e_id]
                    st.warning("Item removido do estoque.")
                    st.rerun()

    with aba2:
        st.markdown('<div class="section-title">Adicionar Novo Item</div>', unsafe_allow_html=True)
        with st.form("form_add_estoque", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                n_item  = st.text_input("Nome do item *")
                n_qtd   = st.number_input("Quantidade *", min_value=0, step=1, value=1)
            with col2:
                n_local = st.text_input("Localização *")
                n_stat  = st.selectbox("Status", ["Disponível","Em Uso","Manutenção","Indisponível"])
            n_obs = st.text_area("Observação (opcional)", height=70)

            if st.form_submit_button("💾 Adicionar ao Estoque", type="primary"):
                if not n_item.strip():
                    st.error("⚠️ Nome obrigatório.")
                else:
                    novo_id = st.session_state.proximo_id_estoque
                    st.session_state.estoque.append({
                        "id":novo_id,"item":n_item.strip(),"quantidade":n_qtd,
                        "localizacao":n_local.strip(),"status":n_stat,"observacao":n_obs.strip()
                    })
                    st.session_state.proximo_id_estoque += 1
                    st.success(f"✅ '{n_item}' adicionado!")
                    st.rerun()


# =============================================================================
# PÁGINA: EMPRÉSTIMOS (admin) – módulo de controle de empréstimo
# =============================================================================
def pagina_emprestimos():
    renderizar_header("🔄 Controle de Empréstimos",
                      "Gerencie o empréstimo de equipamentos para alunos e funcionários.")

    aba1, aba2 = st.tabs(["📋 Empréstimos Ativos", "➕ Novo Empréstimo"])

    with aba1:
        st.markdown('<div class="section-title">Empréstimos em Andamento</div>', unsafe_allow_html=True)

        emps = st.session_state.emprestimos
        if not emps:
            st.info("Nenhum empréstimo registrado."); return

        # Atualiza automaticamente status de atrasados
        for emp in emps:
            if emp["status"] == "Emprestado" and emp["data_devolucao_prevista"]:
                try:
                    dt_prev = datetime.strptime(emp["data_devolucao_prevista"], "%d/%m/%Y")
                    if datetime.now() > dt_prev: emp["status"] = "Atrasado"
                except: pass

        df_emp = pd.DataFrame(emps)
        df_emp = df_emp.rename(columns={
            "id":"ID","equipamento":"Equipamento","aluno":"Usuário",
            "data_retirada":"Retirada","data_devolucao_prevista":"Devolução Prevista",
            "data_devolucao_real":"Devolvido em","status":"Status"
        })
        st.dataframe(df_emp, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("**✅ Registrar Devolução**")
        ativos = [e for e in emps if e["status"] in ["Emprestado","Atrasado"]]
        if ativos:
            opcoes_emp = {f"#{e['id']} – {e['equipamento']} ({e['aluno']})": e["id"] for e in ativos}
            sel_emp    = st.selectbox("Selecionar empréstimo", list(opcoes_emp.keys()), key="sel_dev")
            sel_emp_id = opcoes_emp[sel_emp]
            if st.button("📥 Confirmar Devolução", type="primary"):
                for e in st.session_state.emprestimos:
                    if e["id"] == sel_emp_id:
                        e["status"]              = "Devolvido"
                        e["data_devolucao_real"] = datetime.now().strftime("%d/%m/%Y")
                        # Incrementa quantidade no estoque
                        for item in st.session_state.estoque:
                            if item["item"] == e["equipamento"]:
                                item["quantidade"] += 1
                st.success("✅ Devolução registrada!")
                st.rerun()
        else:
            st.success("✅ Não há empréstimos ativos ou atrasados.")

    with aba2:
        st.markdown('<div class="section-title">Registrar Novo Empréstimo</div>', unsafe_allow_html=True)

        # Lista equipamentos disponíveis no estoque
        disponiveis = [e for e in st.session_state.estoque if e["quantidade"] > 0]
        if not disponiveis:
            st.warning("⚠️ Não há equipamentos disponíveis no estoque."); return

        with st.form("form_emp", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                opcoes_equip = {e["item"]: e["id"] for e in disponiveis}
                equip_nome   = st.selectbox("Equipamento *", list(opcoes_equip.keys()))
                usuario_emp  = st.text_input("Usuário (matrícula ou nome) *")
            with col2:
                dt_retirada  = st.date_input("Data de Retirada *", value=datetime.now().date())
                dt_prevista  = st.date_input("Data Prevista de Devolução *",
                                              value=(datetime.now() + timedelta(days=7)).date())

            if st.form_submit_button("💾 Registrar Empréstimo", type="primary"):
                if not usuario_emp.strip():
                    st.error("⚠️ Informe o usuário.")
                else:
                    emp_id = st.session_state.proximo_id_emprestimo
                    st.session_state.emprestimos.append({
                        "id":                    emp_id,
                        "equipamento":           equip_nome,
                        "aluno":                 usuario_emp.strip(),
                        "data_retirada":         dt_retirada.strftime("%d/%m/%Y"),
                        "data_devolucao_prevista":dt_prevista.strftime("%d/%m/%Y"),
                        "data_devolucao_real":   None,
                        "status":                "Emprestado",
                    })
                    st.session_state.proximo_id_emprestimo += 1
                    # Desconta 1 unidade do estoque
                    for item in st.session_state.estoque:
                        if item["item"] == equip_nome:
                            item["quantidade"] = max(0, item["quantidade"] - 1)
                    st.success(f"✅ Empréstimo #{emp_id} de '{equip_nome}' registrado!")
                    st.rerun()


# =============================================================================
# PÁGINA: RELATÓRIOS (admin) – exportação PDF
# =============================================================================
def pagina_relatorios():
    renderizar_header("📄 Relatórios e Exportações",
                      "Gere relatórios em PDF com filtros personalizados.")

    aba1, aba2 = st.tabs(["📋 Relatório de Chamados", "📦 Relatório de Estoque"])

    with aba1:
        st.markdown('<div class="section-title">Gerar PDF de Chamados</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            r_status = st.multiselect("Filtrar Status",    TODOS_STATUS,           default=TODOS_STATUS,           key="rel_s")
            r_categ  = st.multiselect("Filtrar Categoria", get_nomes_categorias(), default=get_nomes_categorias(), key="rel_c")
        with col2:
            r_prio   = st.multiselect("Filtrar Prioridade",TODAS_PRIORIDADES,      default=TODAS_PRIORIDADES,       key="rel_p")

        filtrados = [c for c in st.session_state.chamados
                     if c["status"] in r_status and c["categoria"] in r_categ and c["prioridade"] in r_prio]

        st.info(f"O relatório incluirá **{len(filtrados)}** chamados.")

        if st.button("📥 Gerar e Baixar PDF de Chamados", type="primary"):
            if filtrados:
                desc = f"Status: {', '.join(r_status)} | Categorias: {', '.join(r_categ)} | Prioridades: {', '.join(r_prio)}"
                pdf_bytes = gerar_pdf_chamados(filtrados, desc)
                st.download_button(
                    label="⬇️ Clique aqui para baixar o PDF",
                    data=pdf_bytes,
                    file_name=f"unichamados_chamados_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf"
                )
            else:
                st.warning("Nenhum chamado corresponde aos filtros.")

    with aba2:
        st.markdown('<div class="section-title">Gerar PDF de Estoque</div>', unsafe_allow_html=True)
        st.info(f"O relatório incluirá **{len(st.session_state.estoque)}** itens do inventário.")
        if st.button("📥 Gerar e Baixar PDF de Estoque", type="primary"):
            pdf_bytes = gerar_pdf_estoque(st.session_state.estoque)
            st.download_button(
                label="⬇️ Clique aqui para baixar o PDF",
                data=pdf_bytes,
                file_name=f"unichamados_estoque_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf"
            )


# =============================================================================
# PÁGINA DE BOAS-VINDAS (não logado)
# =============================================================================
def renderizar_pagina_login():
    """Tela de apresentação exibida para usuários não autenticados."""
    st.markdown("""
    <div class="main-header">
        <h1>🎓 UniChamados</h1>
        <p>Sistema de Gerenciamento de Chamados Universitários · Versão 2.0 – Hackathon Edition</p>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("""
        <div style="text-align:center;padding:3rem 2rem">
            <div style="font-size:4rem">🏫</div>
            <h2 style="color:#1a237e;margin-top:0.5rem">Bem-vindo ao UniChamados</h2>
            <p style="color:#666;font-size:1rem;line-height:1.6">
                Plataforma unificada para abertura, acompanhamento e resolução de
                chamados acadêmicos, de T.I. e de infraestrutura da universidade.
            </p>
            <div style="background:#f5f5f5;border-radius:10px;padding:1.2rem;margin-top:1.5rem;text-align:left">
                <strong style="color:#1a237e">👈 Para acessar:</strong>
                <ol style="margin:0.5rem 0 0 1rem;color:#444;font-size:0.9rem">
                    <li>Abra o painel <strong>lateral esquerdo</strong> (clique na seta ›)</li>
                    <li>Expanda <strong>"Ver credenciais de teste"</strong></li>
                    <li>Digite usuário e senha e clique em <strong>Entrar</strong></li>
                </ol>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### ✨ Funcionalidades do Sistema")
    c1,c2,c3 = st.columns(3)
    for col_r, icone, titulo, desc in [
        (c1,"🎒","Aluno","Abre chamados, define prioridade e acompanha o status em tempo real."),
        (c2,"👔","Funcionário","Recebe atribuições, atende e atualiza o status dos chamados."),
        (c3,"⚙️","Administrador","Gerencia usuários, chamados, estoque, empréstimos e relatórios PDF."),
    ]:
        col_r.markdown(f"""
        <div style="background:white;border:1px solid #e8eaf6;border-radius:10px;padding:1.2rem;text-align:center">
            <div style="font-size:2.5rem">{icone}</div>
            <strong style="color:#1a237e">{titulo}</strong>
            <p style="font-size:0.85rem;color:#666;margin-top:0.5rem">{desc}</p>
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# FUNÇÃO PRINCIPAL – ROTEADOR DE PÁGINAS
# Determina qual função de página chamar com base em pagina_atual
# =============================================================================
def main():
    """
    Ponto de entrada da aplicação.
    Inicializa o estado, renderiza a sidebar e roteia para a página correta.
    """
    # Passo 1: Inicializa todas as estruturas de dados na memória
    inicializar_session_state()

    # Passo 2: Renderiza sempre a barra lateral (login ou menu)
    renderizar_sidebar()

    # Passo 3: Roteamento de páginas
    if not st.session_state.logado:
        renderizar_pagina_login()
        return

    # Mapa de páginas: chave → função a chamar
    paginas = {
        # Páginas compartilhadas
        "home":               pagina_home,
        "notificacoes":       pagina_notificacoes,
        # Páginas do aluno
        "abrir_chamado":      pagina_abrir_chamado,
        "meus_chamados":      pagina_meus_chamados,
        "historico_aluno":    pagina_historico_aluno,
        # Páginas do funcionário
        "chamados_atribuidos":pagina_chamados_atribuidos,
        "historico_func":     pagina_historico_func,
        # Páginas do administrador
        "dashboard":          pagina_dashboard,
        "chamados_admin":     pagina_chamados_admin,
        "usuarios":           pagina_usuarios,
        "categorias":         pagina_categorias,
        "estoque":            pagina_estoque,
        "emprestimos":        pagina_emprestimos,
        "relatorios":         pagina_relatorios,
    }

    # Chama a função correspondente à página atual
    pagina_fn = paginas.get(st.session_state.pagina_atual, pagina_home)
    pagina_fn()


# =============================================================================
# PONTO DE ENTRADA
# Quando rodamos `streamlit run app.py`, o Python executa este bloco.
# =============================================================================
if __name__ == "__main__":
    main()