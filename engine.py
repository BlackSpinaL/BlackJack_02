from dataclasses import dataclass
from typing import List, Optional, Tuple
import math


@dataclass
class TableRules:
    num_decks: int = 8
    dealer_hits_soft_17: bool = False  # False = S17, True = H17
    double_after_split: bool = True
    surrender_allowed: bool = False


@dataclass
class DecisionResult:
    action: str
    action_pt: str
    color: str
    reason: str
    hand_type: str
    hand_total: int


CARD_VALUES = {
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, '10': 10, 'J': 10, 'Q': 10, 'K': 10, 'A': 11
}

HILO_VALUES = {
    '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,
    '7': 0, '8': 0, '9': 0,
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1
}


def normalize_card(card: str) -> str:
    c = card.upper().strip()
    return '10' if c in ['10', 'J', 'Q', 'K'] else c


def evaluate_hand(cards: List[str]) -> Tuple[str, int, bool]:
    if not cards:
        return "EMPTY", 0, False

    is_pair = False
    if len(cards) == 2:
        if CARD_VALUES[cards[0]] == CARD_VALUES[cards[1]]:
            is_pair = True

    total = 0
    aces = 0
    for c in cards:
        total += CARD_VALUES[c]
        if c == 'A':
            aces += 1

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    if total > 21:
        return "BUST", total, False
    if len(cards) == 2 and total == 21:
        return "BLACKJACK", 21, False

    hand_type = "SOFT" if aces > 0 else "HARD"
    return hand_type, total, is_pair
PAIRS_DAS = {
    'A':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'P', '9': 'P', '10': 'P', 'A': 'P'},
    '10': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    '9':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'S', '8': 'P', '9': 'P', '10': 'S', 'A': 'S'},
    '8':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'P', '9': 'P', '10': 'P', 'A': 'P'},
    '7':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '6':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '5':  {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'H', 'A': 'H'},
    '4':  {'2': 'H', '3': 'H', '4': 'H', '5': 'P', '6': 'P', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '3':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '2':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
}

PAIRS_NO_DAS = {
    'A':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'P', '9': 'P', '10': 'P', 'A': 'P'},
    '10': {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    '9':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'S', '8': 'P', '9': 'P', '10': 'S', 'A': 'S'},
    '8':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'P', '9': 'P', '10': 'P', 'A': 'P'},
    '7':  {'2': 'P', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '6':  {'2': 'H', '3': 'P', '4': 'P', '5': 'P', '6': 'P', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '5':  {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'H', 'A': 'H'},
    '4':  {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'H', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '3':  {'2': 'H', '3': 'H', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    '2':  {'2': 'H', '3': 'H', '4': 'P', '5': 'P', '6': 'P', '7': 'P', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
}

SOFT_TOTALS = {
    21: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    20: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    19: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    18: {'2': 'S', '3': 'Ds', '4': 'Ds', '5': 'Ds', '6': 'Ds', '7': 'S', '8': 'S', '9': 'H', '10': 'H', 'A': 'H'},
    17: {'2': 'H', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    16: {'2': 'H', '3': 'H', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    15: {'2': 'H', '3': 'H', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    14: {'2': 'H', '3': 'H', '4': 'H', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    13: {'2': 'H', '3': 'H', '4': 'H', '5': 'H', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
}

HARD_TOTALS = {
    17: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'S', '8': 'S', '9': 'S', '10': 'S', 'A': 'S'},
    16: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'Rh', '10': 'Rh', 'A': 'Rh'},
    15: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'Rh', 'A': 'H'},
    14: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    13: {'2': 'S', '3': 'S', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    12: {'2': 'H', '3': 'H', '4': 'S', '5': 'S', '6': 'S', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
    11: {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'D', 'A': 'H'},
    10: {'2': 'D', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'D', '8': 'D', '9': 'D', '10': 'H', 'A': 'H'},
    9:  {'2': 'H', '3': 'D', '4': 'D', '5': 'D', '6': 'D', '7': 'H', '8': 'H', '9': 'H', '10': 'H', 'A': 'H'},
}
def truncate_true_count(tc: float) -> int:
    return math.trunc(tc)


def apply_hilo_deviations(
    hand_type: str, total: int, is_pair: bool, pair_card: str,
    dealer_up: str, tc: int, rules: TableRules
) -> Optional[Tuple[str, str]]:
    if is_pair:
        if pair_card == '10':
            if dealer_up == '4' and tc >= 6:
                return 'P', f"Índice Hi-Lo (+6): Dividir 10-10 contra 4 (TC {tc:+d})"
            if dealer_up == '5' and tc >= 5:
                return 'P', f"Índice Hi-Lo (+5): Dividir 10-10 contra 5 (TC {tc:+d})"
            if dealer_up == '6' and tc >= 4:
                return 'P', f"Índice Hi-Lo (+4): Dividir 10-10 contra 6 (TC {tc:+d})"
        elif pair_card == '9':
            if dealer_up == '7' and tc >= (3 if rules.double_after_split else 6):
                idx = 3 if rules.double_after_split else 6
                return 'P', f"Índice Hi-Lo (+{idx}): Dividir 9-9 contra 7 (TC {tc:+d})"
            if dealer_up == 'A' and tc >= (1 if (rules.dealer_hits_soft_17 and rules.double_after_split) else 3):
                return 'P', f"Índice Hi-Lo: Dividir 9-9 contra Ás (TC {tc:+d})"
            if dealer_up == '2' and not rules.double_after_split and tc < 0:
                return 'S', f"Índice Hi-Lo (<0): Não dividir 9-9 contra 2 sem DAS (TC {tc:+d})"
        elif pair_card == '8':
            if dealer_up == '10' and not rules.double_after_split and tc >= 6:
                return 'S', f"Índice Hi-Lo (+6): Parar 8-8 contra 10 sem DAS (TC {tc:+d})"

    if hand_type == "HARD":
        if total == 11 and dealer_up == 'A':
            req = 0 if rules.dealer_hits_soft_17 else 1
            if tc >= req:
                return 'D', f"Índice Hi-Lo ({req:+d}): Dobrar 11 contra Ás (TC {tc:+d})"
        if total == 10:
            if dealer_up == '10' and tc >= 4:
                return 'D', f"Índice Hi-Lo (+4): Dobrar 10 contra 10 (TC {tc:+d})"
            if dealer_up == 'A' and tc >= (3 if rules.dealer_hits_soft_17 else 4):
                return 'D', f"Índice Hi-Lo: Dobrar 10 contra Ás (TC {tc:+d})"
            if dealer_up == '9' and tc < -1:
                return 'H', f"Índice Hi-Lo (<-1): Não dobrar 10 contra 9 (TC {tc:+d})"
        if total == 9:
            if dealer_up == '2' and tc >= 1:
                return 'D', f"Índice Hi-Lo (+1): Dobrar 9 contra 2 (TC {tc:+d})"
            if dealer_up == '7' and tc >= 3:
                return 'D', f"Índice Hi-Lo (+3): Dobrar 9 contra 7 (TC {tc:+d})"
            if dealer_up == '3' and tc < 0:
                return 'H', f"Índice Hi-Lo (<0): Pedir 9 contra 3 (TC {tc:+d})"

        if total == 16:
            if dealer_up == '10' and tc >= 0:
                return 'S', f"Índice Hi-Lo (0): Parar 16 contra 10 (TC {tc:+d})"
            if dealer_up == '9' and tc >= 5:
                return 'S', f"Índice Hi-Lo (+5): Parar 16 contra 9 (TC {tc:+d})"
            if dealer_up == 'A' and rules.dealer_hits_soft_17 and tc >= 4:
                return 'S', f"Índice Hi-Lo (+4 H17): Parar 16 contra Ás (TC {tc:+d})"
        if total == 15:
            if dealer_up == '10' and tc >= 4:
                return 'S', f"Índice Hi-Lo (+4): Parar 15 contra 10 (TC {tc:+d})"
            if dealer_up == 'A' and rules.dealer_hits_soft_17 and tc >= 5:
                return 'S', f"Índice Hi-Lo (+5 H17): Parar 15 contra Ás (TC {tc:+d})"
        if total == 13:
            if dealer_up == '2' and tc < 0:
                return 'H', f"Índice Hi-Lo (<0): Pedir 13 contra 2 (TC {tc:+d})"
            if dealer_up == '3' and tc < -1:
                return 'H', f"Índice Hi-Lo (<-1): Pedir 13 contra 3 (TC {tc:+d})"
        if total == 12:
            if dealer_up == '2' and tc >= 3:
                return 'S', f"Índice Hi-Lo (+3): Parar 12 contra 2 (TC {tc:+d})"
            if dealer_up == '3' and tc >= 2:
                return 'S', f"Índice Hi-Lo (+2): Parar 12 contra 3 (TC {tc:+d})"
            if dealer_up == '4' and tc < 0:
                return 'H', f"Índice Hi-Lo (<0): Pedir 12 contra 4 (TC {tc:+d})"
            if dealer_up == '5' and tc < -1:
                return 'H', f"Índice Hi-Lo (<-1): Pedir 12 contra 5 (TC {tc:+d})"
            if dealer_up == '6' and tc < 0:
                return 'H', f"Índice Hi-Lo (<0): Pedir 12 contra 6 (TC {tc:+d})"

    if hand_type == "SOFT" and total == 18 and dealer_up == 'A':
        if not rules.dealer_hits_soft_17 and tc >= 1:
            return 'S', f"Índice Hi-Lo (+1 S17): Parar Soft 18 contra Ás (TC {tc:+d})"

    return None


def get_optimal_action(
    dealer_cards: List[str],
    player_cards: List[str],
    rules: TableRules = TableRules(),
    true_count: Optional[float] = None
) -> DecisionResult:
    d_cards = [normalize_card(c) for c in dealer_cards]
    p_cards = [normalize_card(c) for c in player_cards]

    hand_type, total, is_pair = evaluate_hand(p_cards)
    num_cards = len(p_cards)

    if hand_type == "BUST":
        return DecisionResult("BUST", "ESTOUROU (>21)", "#FF4B4B", "Mão ultrapassou 21 pontos.", hand_type, total)
    if hand_type == "BLACKJACK":
        return DecisionResult("BLACKJACK", "BLACKJACK NATURAL!", "#00CC66", "21 nas duas primeiras cartas (Paga 3:2).", hand_type, 21)
    if total == 21:
        return DecisionResult("STAND", "PARAR (STAND)", "#00CC66", "Você já atingiu 21 pontos.", hand_type, 21)

    if len(d_cards) > 1:
        _, d_total, _ = evaluate_hand(d_cards)
        if d_total > 21:
            return DecisionResult("WIN", "VITÓRIA (DEALER ESTOUROU)", "#00CC66", f"Dealer somou {d_total}.", hand_type, total)
        if d_total >= 17:
            if total > d_total:
                return DecisionResult("WIN", "VITÓRIA", "#00CC66", f"Sua mão ({total}) vence o dealer ({d_total}).", hand_type, total)
            elif total == d_total:
                return DecisionResult("PUSH", "EMPATE (PUSH)", "#FFA500", f"Empate em {total}. Aposta devolvida.", hand_type, total)
            else:
                return DecisionResult("LOSE", "DERROTA", "#FF4B4B", f"Dealer ({d_total}) vence sua mão ({total}).", hand_type, total)

    dealer_up = d_cards[0]
    raw_code = None
    reason = "Estratégia Básica Matemática (Tabela 1 - Stanford Wong)."

    if true_count is not None:
        tc_trunc = truncate_true_count(true_count)
        pair_card = p_cards[0] if is_pair else ""
        deviation = apply_hilo_deviations(hand_type, total, is_pair, pair_card, dealer_up, tc_trunc, rules)
        if deviation:
            raw_code, reason = deviation

    if raw_code is None:
        if is_pair and num_cards == 2:
            pair_table = PAIRS_DAS if rules.double_after_split else PAIRS_NO_DAS
            raw_code = pair_table[p_cards[0]][dealer_up]
            if raw_code == 'P':
                reason = f"Par de {p_cards[0]} contra {dealer_up} do dealer: dividir maximiza o +EV."

        if raw_code is None or raw_code != 'P':
            if hand_type == "SOFT":
                raw_code = SOFT_TOTALS.get(total, {}).get(dealer_up, 'S')
                reason = f"Mão Soft {total} contra {dealer_up} do dealer."
            else:
                if total >= 17:
                    raw_code = 'S'
                    reason = f"Hard {total}: sempre parar com 17 ou mais."
                elif total <= 8:
                    raw_code = 'H'
                    reason = f"Hard {total}: risco zero de estourar, pedir carta."
                else:
                    raw_code = HARD_TOTALS[total][dealer_up]
                    reason = f"Hard {total} contra {dealer_up} do dealer."

    if rules.dealer_hits_soft_17 and true_count is None:
        if hand_type == "HARD" and total == 11 and dealer_up == 'A':
            raw_code = 'D'
            reason = "Regra H17: Dobrar 11 contra Ás do dealer."
        elif hand_type == "SOFT" and total == 18 and dealer_up == '2':
            raw_code = 'Ds'
            reason = "Regra H17: Dobrar Soft 18 contra 2 (ou parar se 3+ cartas)."

    can_double = (num_cards == 2)
    can_split = (is_pair and num_cards == 2)
    can_surrender = (rules.surrender_allowed and num_cards == 2)

    if raw_code == 'P' and not can_split:
        raw_code = 'H' if total < 17 else 'S'

    if raw_code == 'Rh':
        if can_surrender:
            return DecisionResult("SURRENDER", "RENDER-SE (SURRENDER)", "#A855F7", "Desistir recupera 50% da aposta nesta situação desfavorável.", hand_type, total)
        else:
            raw_code = 'H'
            reason += " (Surrender indisponível -> Fallback para Hit)."

    if raw_code == 'D':
        if can_double:
            return DecisionResult("DOUBLE", "DOBRAR APOSTA (DOUBLE)", "#3B82F6", reason + " (Recebe apenas 1 carta).", hand_type, total)
        else:
            raw_code = 'H'
            reason += f" (Mão com {num_cards} cartas não pode dobrar -> Fallback para Hit)."

    if raw_code == 'Ds':
        if can_double:
            return DecisionResult("DOUBLE", "DOBRAR APOSTA (DOUBLE)", "#3B82F6", reason + " (Recebe apenas 1 carta).", hand_type, total)
        else:
            raw_code = 'S'
            reason += f" (Mão com {num_cards} cartas não pode dobrar -> Fallback para Stand)."

    if raw_code == 'P':
        return DecisionResult("SPLIT", "DIVIDIR PAR (SPLIT)", "#EAB308", reason, hand_type, total)

    if raw_code == 'S':
        return DecisionResult("STAND", "PARAR (STAND)", "#22C55E", reason, hand_type, total)

    return DecisionResult("HIT", "PEDIR CARTA (HIT)", "#F97316", reason, hand_type, total)
