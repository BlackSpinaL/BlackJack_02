import streamlit as st
from engine import get_optimal_action, TableRules, HILO_VALUES

st.set_page_config(page_title="Blackjack EV Engine", page_icon="♠️", layout="wide")

if "dealer_cards" not in st.session_state:
    st.session_state.dealer_cards = []
if "player_cards" not in st.session_state:
    st.session_state.player_cards = []
if "running_count" not in st.session_state:
    st.session_state.running_count = 0
if "cards_seen" not in st.session_state:
    st.session_state.cards_seen = 0

CARDS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']


def register_card_for_count(card: str):
    if st.session_state.use_hilo:
        st.session_state.running_count += HILO_VALUES[card]
        st.session_state.cards_seen += 1


def add_dealer_card(card: str):
    st.session_state.dealer_cards.append(card)
    register_card_for_count(card)


def add_player_card(card: str):
    st.session_state.player_cards.append(card)
    register_card_for_count(card)


def next_round():
    st.session_state.dealer_cards = []
    st.session_state.player_cards = []


def reset_shoe():
    st.session_state.dealer_cards = []
    st.session_state.player_cards = []
    st.session_state.running_count = 0
    st.session_state.cards_seen = 0


with st.sidebar:
    st.header("⚙️ Regras da Mesa Ao Vivo")
    num_decks = st.selectbox("Número de Baralhos no Sapato", [8, 6, 4, 2, 1], index=0)
    h17 = st.radio(
        "Regra do Dealer no Soft 17:",
        options=[False, True],
        format_func=lambda x: "Dealer PARA no Soft 17 (S17)" if not x else "Dealer COMPRA no Soft 17 (H17)"
    )
    das = st.checkbox("Permite Dobrar após Dividir (DAS)", value=True)
    surrender = st.checkbox("Permite Rendição (Surrender)", value=False)

    st.divider()
    st.header("📊 Contagem Hi-Lo (Opcional)")
    use_hilo = st.toggle("Ativar Desvios Hi-Lo (Cap. 3)", value=False, key="use_hilo")

    if use_hilo:
        decks_remaining = max(0.5, num_decks - (st.session_state.cards_seen / 52.0))
        true_count = st.session_state.running_count / decks_remaining

        col_c1, col_c2 = st.columns(2)
        col_c1.metric("Running Count", f"{st.session_state.running_count:+d}")
        col_c2.metric("True Count", f"{true_count:+.1f}")
        st.caption(f"Baralhos restantes estimados: {decks_remaining:.1f}")

        st.markdown("**Registrar cartas de outros jogadores:**")
        other_cols = st.columns(3)
        if other_cols[0].button("2-6 (+1)", use_container_width=True):
            st.session_state.running_count += 1
            st.session_state.cards_seen += 1
            st.rerun()
        if other_cols[1].button("7-9 (0)", use_container_width=True):
            st.session_state.cards_seen += 1
            st.rerun()
        if other_cols[2].button("10-A (-1)", use_container_width=True):
            st.session_state.running_count -= 1
            st.session_state.cards_seen += 1
            st.rerun()

        if st.button("🔄 Novo Embaralhamento (Reset Shoe)", use_container_width=True):
            reset_shoe()
            st.rerun()
    else:
        true_count = None

rules = TableRules(
    num_decks=num_decks,
    dealer_hits_soft_17=h17,
    double_after_split=das,
    surrender_allowed=surrender
)

st.title("♠️ Blackjack Decision Engine — Stanford Wong")

col_dealer, col_player = st.columns(2)

with col_dealer:
    st.subheader("🎩 Cartas do Dealer")
    d_display = "  |  ".join(st.session_state.dealer_cards) if st.session_state.dealer_cards else "Nenhuma carta selecionada"
    st.info(f"**Mesa Dealer:** {d_display}")

    d_rows = [CARDS[:7], CARDS[7:]]
    for row in d_rows:
        cols = st.columns(len(row))
        for idx, card in enumerate(row):
            if cols[idx].button(card, key=f"d_{card}", use_container_width=True):
                add_dealer_card(card)
                st.rerun()

with col_player:
    st.subheader("👤 Suas Cartas")
    p_display = "  |  ".join(st.session_state.player_cards) if st.session_state.player_cards else "Nenhuma carta selecionada"
    st.success(f"**Sua Mão:** {p_display}")

    p_rows = [CARDS[:7], CARDS[7:]]
    for row in p_rows:
        cols = st.columns(len(row))
        for idx, card in enumerate(row):
            if cols[idx].button(card, key=f"p_{card}", use_container_width=True):
                add_player_card(card)
                st.rerun()

st.write("")
ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 1, 1])
if ctrl_col1.button("▶️ NOVA RODADA (Limpar Mesa)", type="primary", use_container_width=True):
    next_round()
    st.rerun()
if ctrl_col2.button("⬅️ Desfazer Carta Dealer", use_container_width=True):
    if st.session_state.dealer_cards:
        removed = st.session_state.dealer_cards.pop()
        if use_hilo:
            st.session_state.running_count -= HILO_VALUES[removed]
            st.session_state.cards_seen = max(0, st.session_state.cards_seen - 1)
        st.rerun()
if ctrl_col3.button("⬅️ Desfazer Minha Carta", use_container_width=True):
    if st.session_state.player_cards:
        removed = st.session_state.player_cards.pop()
        if use_hilo:
            st.session_state.running_count -= HILO_VALUES[removed]
            st.session_state.cards_seen = max(0, st.session_state.cards_seen - 1)
        st.rerun()

st.divider()

if st.session_state.dealer_cards and len(st.session_state.player_cards) >= 2:
    res = get_optimal_action(
        dealer_cards=st.session_state.dealer_cards,
        player_cards=st.session_state.player_cards,
        rules=rules,
        true_count=true_count if use_hilo else None
    )

    st.markdown(
        f"""
        <div style="background-color: {res.color}; padding: 24px; border-radius: 12px; text-align: center; color: white;">
            <h1 style="margin: 0; font-size: 42px; letter-spacing: 1px;">{res.action_pt}</h1>
            <p style="margin: 8px 0 0 0; font-size: 18px; opacity: 0.95;">
                Mão: <b>{res.hand_type} {res.hand_total}</b> ({len(st.session_state.player_cards)} cartas) | Dealer: <b>{st.session_state.dealer_cards[0]}</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.caption(f"📐 **Fundamento Matemático:** {res.reason}")

    if st.session_state.dealer_cards[0] == 'A' and len(st.session_state.player_cards) == 2:
        if use_hilo and true_count is not None and true_count >= 3.0:
            st.warning("🛡️ **SEGURO (INSURANCE):** True Count ≥ +3.0! Segundo a Tabela 3 (pág. 46), comprar seguro é matematicamente lucrativo agora.")
        else:
            st.info("🚫 **NÃO COMPRE SEGURO (INSURANCE):** Segundo o Capítulo 2 (pág. 37), o seguro tem expectativa negativa sem contagem alta.")
else:
    st.info("👆 Clique na **carta aberta do Dealer** e nas **suas 2 primeiras cartas** para receber a decisão instantânea.")
from engine import get_optimal_action, TableRules


def test_soft_18_vs_dealer_9():
    res = get_optimal_action(['9'], ['A', '7'])
    assert res.action == "HIT"


def test_soft_18_multicard_fallback_stand():
    res = get_optimal_action(['3'], ['A', '2', '5'])
    assert res.action == "STAND"
    assert res.hand_total == 18


def test_pair_of_8s_always_split():
    res = get_optimal_action(['10'], ['8', '8'])
    assert res.action == "SPLIT"


def test_multicard_16_vs_10():
    rules = TableRules(surrender_allowed=True)
    res = get_optimal_action(['10'], ['5', '4', '4', '3'], rules=rules)
    assert res.action == "HIT"
    assert res.hand_total == 16


def test_hilo_deviation_16_vs_10():
    res_negative = get_optimal_action(['10'], ['10', '6'], true_count=-1.5)
    res_positive = get_optimal_action(['10'], ['10', '6'], true_count=0.5)
    assert res_negative.action == "HIT"
    assert res_positive.action == "STAND"


def test_ace_dynamic_downgrade():
    res = get_optimal_action(['6'], ['A', '7', '8'])
    assert res.hand_type == "HARD"
    assert res.hand_total == 16
    assert res.action == "STAND"
