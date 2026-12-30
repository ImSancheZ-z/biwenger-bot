"""HTML del panel: el mismo lenguaje visual del dashboard de referencia
(tarjetas, tipografía, tablas con foto) aplicado a los datos de Jose.
"""
from __future__ import annotations

import html
from typing import Optional

from analysis.present import format_millions
from biwenger.images import player_photo_url, team_shield_url, user_avatar_url

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Barlow+Condensed:wght@600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > section,
[data-testid="stMain"] { background-color: #F0F2F5 !important; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { background: #F0F2F5 !important; padding-top: 0.8rem; padding-bottom: 2.5rem; max-width: 1180px; }

.main-header {
    background: #ffffff;
    border: 1px solid #D5DBE6;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 12px;
}
.main-header h1 {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: #142033;
    margin: 0;
    letter-spacing: 0.3px;
}
.main-header .subtitle { color: #3E4C63; font-size: 0.88rem; margin-top: 2px; }

.kpi-row { display: flex; gap: 14px; margin-bottom: 8px; flex-wrap: wrap; }
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #DDE1E9;
    border-radius: 12px;
    padding: 18px 22px;
    flex: 1;
    min-width: 150px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}
.kpi-card .kpi-label {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.6px;
    text-transform: uppercase; color: #3E4C63; margin-bottom: 6px;
}
.kpi-card .kpi-value {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 1.9rem; font-weight: 700; color: #1A2232; line-height: 1;
}
.kpi-card .kpi-sub { font-size: 0.78rem; color: #3E4C63; margin-top: 4px; }

.stTabs [data-baseweb="tab-list"],
.stTabs [role="tablist"] {
    gap: 2px; background: #FFFFFF; border-radius: 10px; padding: 5px;
    border: 1px solid #DDE1E9; margin-bottom: 4px;
}
.stTabs [data-baseweb="tab"],
.stTabs [data-testid="stTab"] {
    border-radius: 7px; padding: 7px 16px; font-weight: 600; font-size: 0.82rem;
    color: #6B7A99; background: transparent;
}
.stTabs [aria-selected="true"] {
    background: rgba(59,123,245,0.10) !important;
    color: #3B7BF5 !important;
    font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] { display: none !important; }

[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {
    font-family: 'Barlow Condensed', sans-serif !important;
    color: #1A2232 !important;
    letter-spacing: 0.3px;
}
[data-testid="stDataFrame"] {
    background: #fff; border: 1px solid #DDE1E9; border-radius: 12px; overflow: hidden;
}

.section-header {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 1.45rem; font-weight: 700; color: #1A2232;
    border-left: 3px solid #3B7BF5; padding-left: 12px; margin: 8px 0 12px 0;
}
.refresh-info {
    background: #E8EBF0; border: 1px solid #DDE1E9; border-radius: 8px;
    padding: 8px 14px; font-size: 0.78rem; color: #3B7BF5; margin: 4px 0 14px;
}

.table-wrap {
    background: #fff; border: 1px solid #DDE1E9; border-radius: 12px;
    overflow: auto; margin-bottom: 8px;
}
.player-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; background: #FFFFFF; }
.player-table th {
    background: #E8EBF0; color: #6B7A99; font-size: 0.7rem; font-weight: 700;
    letter-spacing: 1px; text-transform: uppercase; padding: 10px 14px;
    text-align: left; border-bottom: 1px solid #DDE1E9;
}
.player-table td {
    padding: 10px 14px; border-bottom: 1px solid #DDE1E9;
    vertical-align: middle; color: #1A2232;
}
.player-table tr:hover td { background: #F7F8FB; }
.cell-primary { color: #1A2232; font-weight: 600; }
.cell-muted { color: #6B7A99; font-size: 0.82rem; }
.cell-money { color: #3B7BF5; font-weight: 600; }
.cell-date { color: #6B7A99; font-size: 0.78rem; }
.badge {
    display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.4px;
}
.pos-PT, .pos-POR { background:#dbeafe; color:#1d4ed8; }
.pos-DF, .pos-DEF { background:#d1fae5; color:#047857; }
.pos-MC, .pos-MED { background:#ede9fe; color:#6d28d9; }
.pos-DL, .pos-DEL { background:#fee2e2; color:#b91c1c; }
.pos-ENT { background:#E8EBF0; color:#6B7A99; }
.var-pos { color:#059669; font-weight:600; }
.var-neg { color:#dc2626; font-weight:600; }
.var-neu { color:#6B7A99; }
img.player-photo {
    width: 32px; height: 32px; border-radius: 50%; object-fit: cover; background: #E8EBF0; flex: 0 0 auto;
}
img.player-photo.lg { width: 32px; height: 32px; }
img.shield { width: 16px; height: 16px; object-fit: contain; vertical-align: middle; margin-right: 6px; }
img.shield.badge-only { margin-right: 0; }
img.owner-avatar {
    width: 22px; height: 22px; border-radius: 50%; object-fit: cover;
    vertical-align: middle; margin-right: 6px;
}
.soon-grid { display: flex; flex-wrap: wrap; gap: 6px; margin: 2px 0 12px; }
.soon-card, .player-card {
    background: #fff; border: 1px solid #D5DBE6; border-radius: 10px;
    padding: 0; display: block;
    flex: 1 1 280px; min-width: min(100%, 280px);
}
.soon-card > summary, .player-card > summary {
    display: flex; gap: 8px; align-items: center;
    padding: 6px 8px; cursor: pointer; list-style: none;
}
.soon-card > summary::-webkit-details-marker,
.player-card > summary::-webkit-details-marker { display: none; }
.player-card .meta, .soon-card .meta { min-width: 0; flex: 1; }
.card-line { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
.card-line + .card-line { margin-top: 2px; }
.card-chevron {
    flex: 0 0 auto; color: #3B7BF5; font-size: 0.85rem; line-height: 1;
    width: 14px; text-align: center;
}
.player-card[open] .card-chevron, .soon-card[open] .card-chevron { transform: rotate(180deg); }
.player-card .price, .soon-card .price {
    margin-left: auto; text-align: right; flex: 0 0 auto;
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 1.05rem; font-weight: 700; color: #142033; line-height: 1.05;
    min-width: 4.6rem;
}
.player-card .price small, .soon-card .price small {
    display: block; font-family: Inter, sans-serif; font-size: 0.68rem; font-weight: 600; color: #3E4C63;
    white-space: nowrap;
}
.price small.gap-good { color: #047857; }
.price small.gap-bad { color: #b91c1c; }
.chance-badge, .pts-badge, .status-icon {
    display: inline-flex; align-items: center; justify-content: center;
    border-radius: 999px; font-size: 0.72rem; font-weight: 700; line-height: 1;
}
.chance-badge { padding: 3px 7px; background: #eef3ff; color: #1d4ed8; }
.pts-badge { padding: 3px 7px; background: #f3f4f6; color: #142033; }
.status-icon { width: 18px; height: 18px; font-size: 0.72rem; }
.st-injured, .st-sanctioned, .st-discarded { background: #fee2e2; color: #b91c1c; }
.st-doubt, .st-warned { background: #fef3c7; color: #92400e; }
.more-body { padding: 0 8px 7px 48px; font-size: 0.76rem; color: #3E4C63; line-height: 1.35; }
.more-body div + div { margin-top: 2px; }
.open-pill {
    display: inline-block; padding: 2px 8px; border-radius: 999px;
    background: #e7f6ee; color: #0f6b43; font-size: 0.72rem; font-weight: 700;
}
.soon-card .count, .player-card .count {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 1.15rem; font-weight: 700; color: #3B7BF5; line-height: 1;
}
.count-pill {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 1.2rem; font-weight: 700; color: #3B7BF5;
}
@media (max-width: 768px) {
    .block-container { padding-left: 0.7rem !important; padding-right: 0.7rem !important; }
    .main-header { padding: 12px 14px !important; }
    .main-header h1 { font-size: 1.55rem !important; }
    .kpi-row { gap: 8px; }
    .kpi-card { min-width: calc(50% - 8px); padding: 12px; }
    .kpi-card .kpi-value { font-size: 1.45rem; }
    .soon-card, .player-card { flex-basis: 100%; }
    img.player-photo.lg { width: 30px; height: 30px; }
    .section-header { font-size: 1.25rem; }
    div[data-testid="stMarkdownContainer"]:has(.player-table) { overflow-x: auto; }
    .player-table { min-width: 640px; font-size: 0.8rem; }
    .player-table th, .player-table td { padding: 8px 10px; }
    [data-testid="stPills"] button { min-height: 44px; }
}
</style>
"""

_POS_CLASS = {"PT": "pos-PT", "DF": "pos-DF", "MC": "pos-MC", "DL": "pos-DL", "ENT": "pos-ENT"}
_STATUS_ICON = {
    "injured": ("✚", "Lesionado", "st-injured"),
    "doubt": ("?", "Duda", "st-doubt"),
    "sanctioned": ("■", "Sancionado", "st-sanctioned"),
    "discarded": ("×", "Descartado", "st-discarded"),
    "warned": ("!", "Apercibido", "st-warned"),
}


def _esc(value) -> str:
    if value is None or value == "":
        return "—"
    return html.escape(str(value))


def _attr(value) -> str:
    return html.escape(str(value), quote=True)


def _euro_dots(value: int) -> str:
    return f"{abs(int(value)):,.0f} €".replace(",", ".")


def variation_html(value) -> str:
    if value is None:
        return '<span class="var-neu">—</span>'
    if value > 0:
        return f'<span class="var-pos">▲ +{_euro_dots(value)}</span>'
    if value < 0:
        return f'<span class="var-neg">▼ -{_euro_dots(value)}</span>'
    return '<span class="var-neu">— 0 €</span>'


def position_badge(position: Optional[str]) -> str:
    label = position or "?"
    css = _POS_CLASS.get(label, "pos-ENT")
    return f'<span class="badge {css}">{_esc(label)}</span>'


def photo_img(url: Optional[str], alt: str = "", large: bool = False) -> str:
    if not url:
        return ""
    css = "player-photo lg" if large else "player-photo"
    return (
        f'<img class="{css}" src="{_attr(url)}" alt="{_attr(alt)}" '
        'loading="lazy" decoding="async">'
    )


def shield_name(name, shield_url: Optional[str]) -> str:
    image = f'<img class="shield" src="{_attr(shield_url)}" alt="" loading="lazy">' if shield_url else ""
    return f"{image}<span class=\"cell-muted\">{_esc(name)}</span>"


def shield_badge(shield_url: Optional[str], team: Optional[str] = None) -> str:
    if not shield_url:
        return ""
    alt = team or ""
    return f'<img class="shield badge-only" src="{_attr(shield_url)}" alt="{_attr(alt)}" loading="lazy">'


def status_icon(status: Optional[str], label: Optional[str] = None) -> str:
    info = _STATUS_ICON.get(status or "")
    if not info:
        return ""
    symbol, default_label, css = info
    title = label or default_label
    return (
        f'<span class="status-icon {css}" title="{_attr(title)}" '
        f'aria-label="{_attr(title)}">{symbol}</span>'
    )


def _more_html(item: dict) -> str:
    lines = []
    if item.get("team"):
        lines.append("Equipo: " + _esc(item.get("team")))
    status = item.get("status")
    if item.get("status_label") and status not in (None, "", "ok"):
        text = "Estado: " + _esc(item.get("status_label"))
        if item.get("status_info"):
            text += ". " + _esc(item.get("status_info"))
        lines.append(text)
    elif item.get("status_info"):
        lines.append(_esc(item.get("status_info")))
    if item.get("explanation"):
        lines.append(_esc(item.get("explanation")))
    if item.get("range"):
        lines.append("Rango: " + _esc(item.get("range")))
    for extra in item.get("more") or []:
        if extra:
            lines.append(_esc(extra))
    if not lines:
        return ""
    body = "".join(f"<div>{line}</div>" for line in lines)
    return f'<div class="more-body">{body}</div>'


def player_card_html(item: dict, *, css_class: str = "player-card") -> str:
    chance = item.get("chance")
    expected = item.get("expected")
    price = item.get("price")
    price_note = item.get("price_note")
    bits = [
        f'<details class="{css_class}"><summary>',
        photo_img(item.get("photo"), item.get("name") or "", large=True),
        '<div class="meta"><div class="card-line"><strong class="cell-primary">',
        _esc(item.get("name")),
        "</strong>",
        position_badge(item.get("position")),
        status_icon(item.get("status"), item.get("status_label")),
        "</div><div class=\"card-line\">",
        shield_badge(item.get("shield"), item.get("team")),
    ]
    if chance:
        bits.append(f'<span class="chance-badge">{_esc(chance)}</span>')
    if expected:
        bits.append(f'<span class="pts-badge">{_esc(expected)}</span>')
    if item.get("pill"):
        bits.append(f'<span class="open-pill">{_esc(item["pill"])}</span>')
    if item.get("countdown"):
        bits.append(f'<span class="count">{_esc(item["countdown"])}</span>')
    bits.append("</div></div>")
    if price:
        bits.append('<div class="price">' + _esc(price))
        if price_note:
            bits.append("<small>" + _esc(price_note) + "</small>")
        if item.get("gap"):
            tone = item.get("gap_tone") if item.get("gap_tone") in ("gap-good", "gap-bad") else ""
            bits.append(f'<small class="{tone}">' + _esc(item.get("gap")) + "</small>")
        bits.append("</div>")
    bits.append('<span class="card-chevron" aria-hidden="true">▾</span></summary>')
    bits.append(_more_html(item))
    bits.append("</details>")
    return "".join(bits)


def owner_name(name, avatar_url: Optional[str]) -> str:
    image = f'<img class="owner-avatar" src="{_attr(avatar_url)}" alt="" loading="lazy">' if avatar_url else ""
    return f"{image}<span class=\"cell-muted\">{_esc(name)}</span>"


def header_html(title: str, subtitle: str) -> str:
    return (
        '<div class="main-header"><h1>'
        + _esc(title)
        + '</h1><div class="subtitle">'
        + _esc(subtitle)
        + "</div></div>"
    )


def kpi_html(items: list[tuple[str, str, str]]) -> str:
    cards = []
    for label, value, sub in items:
        cards.append(
            '<div class="kpi-card"><div class="kpi-label">'
            + _esc(label)
            + '</div><div class="kpi-value">'
            + _esc(value)
            + '</div><div class="kpi-sub">'
            + _esc(sub)
            + "</div></div>"
        )
    return '<div class="kpi-row">' + "".join(cards) + "</div>"


def section_header(title: str) -> str:
    return f'<div class="section-header">{_esc(title)}</div>'


def note_html(text: str) -> str:
    return f'<div class="refresh-info">{_esc(text)}</div>'


def _table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join("<th></th>" if header == "" else f"<th>{_esc(header)}</th>" for header in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table class="player-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def render_open_cards(items: list[dict]) -> str:
    """Tarjetas de cláusulas ya ejecutables. El detalle se abre al pulsar la tarjeta."""
    if not items:
        return '<p class="cell-muted">Ninguna cláusula rival está ejecutable con estos filtros.</p>'
    cards = []
    for item in items:
        card = dict(item)
        card["price"] = item.get("clause") or item.get("price")
        card["price_note"] = "cláusula"
        card["pill"] = "Ya"
        extra = list(item.get("more") or [])
        if item.get("owner"):
            extra.append("Dueño: " + str(item.get("owner")))
        if item.get("price"):
            extra.append("Valor: " + str(item.get("price")))
        if item.get("gap_detail"):
            extra.append(str(item.get("gap_detail")))
        card["more"] = extra
        cards.append(player_card_html(card))
    return '<div class="soon-grid">' + "".join(cards) + "</div>"


def render_player_cards(items: list[dict]) -> str:
    """Tarjetas compactas: foto, nombre, escudo, puesto, precio, estado, % y puntos."""
    if not items:
        return '<p class="cell-muted">No hay jugadores con estos filtros.</p>'
    return '<div class="soon-grid">' + "".join(player_card_html(item) for item in items) + "</div>"


def render_market_cards(items: list[dict]) -> str:
    if not items:
        return '<p class="cell-muted">No hay jugadores en venta con ese filtro.</p>'
    cards = []
    for item in items:
        card = dict(item)
        extra = list(item.get("more") or [])
        if item.get("seller"):
            extra.append("Vendedor: " + str(item.get("seller")))
        if item.get("closes"):
            extra.append("Cierra: " + str(item.get("closes")))
        if item.get("action"):
            extra.append("Qué hacer: " + str(item.get("action")))
        if item.get("bid"):
            extra.append(str(item.get("bid")))
        card["more"] = extra
        cards.append(player_card_html(card))
    return '<div class="soon-grid">' + "".join(cards) + "</div>"


def render_soon_cards(items: list[dict]) -> str:
    if not items:
        return '<p class="cell-muted">Ninguna cláusula de tus rivales se desbloquea en ese plazo.</p>'
    cards = []
    for item in items:
        card = dict(item)
        card["price"] = item.get("clause") or item.get("price")
        card["price_note"] = "cláusula"
        card["countdown"] = item.get("remaining")
        extra = list(item.get("more") or [])
        if item.get("owner"):
            extra.append("Dueño: " + str(item.get("owner")))
        if item.get("unlock"):
            extra.append("Desbloqueo: " + str(item.get("unlock")))
        if item.get("price"):
            extra.append("Valor: " + str(item.get("price")))
        if item.get("gap_detail"):
            extra.append(str(item.get("gap_detail")))
        card["more"] = extra
        cards.append(player_card_html(card, css_class="soon-card"))
    return '<div class="soon-grid">' + "".join(cards) + "</div>"


def render_clause_table(items: list[dict], *, countdown: bool) -> str:
    if not items:
        message = (
            "Ninguna cláusula se desbloquea en ese plazo."
            if countdown
            else "Ninguna cláusula rival está ejecutable con estos filtros."
        )
        return f'<p class="cell-muted">{message}</p>'
    headers = ["", "Jugador", "Pos", "Equipo", "Propietario", "Cláusula", "Valor", "Variación"]
    if countdown:
        headers += ["Queda", "Fecha"]
    rows = []
    for item in items:
        row = [
            photo_img(item.get("photo"), item.get("name") or ""),
            f'<strong class="cell-primary">{_esc(item.get("name"))}</strong>',
            position_badge(item.get("position")),
            shield_name(item.get("team"), item.get("shield")),
            owner_name(item.get("owner"), item.get("owner_icon")),
            f'<span class="cell-money">{_esc(item.get("clause"))}</span>',
            _esc(item.get("price")),
            variation_html(item.get("variation")),
        ]
        if countdown:
            row.append(f'<span class="count-pill">{_esc(item.get("remaining"))}</span>')
            row.append(f'<span class="cell-date">{_esc(item.get("unlock"))}</span>')
        rows.append(row)
    return _table(headers, rows)


def render_riser_table(players) -> str:
    if not players:
        return '<p class="cell-muted">Hoy ningún jugador del catálogo sube de precio.</p>'
    rows = []
    for index, player in enumerate(players, start=1):
        rows.append([
            f'<span class="cell-muted">#{index}</span>',
            photo_img(player_photo_url(player.id), player.name),
            f'<strong class="cell-primary">{_esc(player.name)}</strong>',
            position_badge(player.position_name),
            shield_name(player.team_name, team_shield_url(player.team_id)),
            _esc(format_millions(player.price)),
            variation_html(player.price_increment),
        ])
    return _table(["#", "", "Jugador", "Pos", "Equipo", "Valor", "Variación hoy"], rows)


def render_recent_clauses(moves: list[dict], players_by_id: dict) -> str:
    if not moves:
        return '<p class="cell-muted">No hay clausulazos en los últimos 7 días dentro del tablón cargado.</p>'
    rows = []
    for move in moves:
        player = players_by_id.get(move.get("player_id"))
        photo = photo_img(player_photo_url(player.id), player.name) if player else ""
        name = player.name if player else move.get("jugador")
        when = unlock_label_from_ts(move.get("date"))
        rows.append([
            f'<span class="cell-date">{_esc(when)}</span>',
            photo,
            f'<strong class="cell-primary">{_esc(name)}</strong>',
            _esc(move.get("de")),
            _esc(move.get("a")),
            f'<span class="cell-money">{_esc(format_millions(move.get("importe")))}</span>',
        ])
    return _table(["Fecha", "", "Jugador", "De", "A", "Importe"], rows)


def unlock_label_from_ts(timestamp) -> str:
    from analysis.present import unlock_datetime_label

    return unlock_datetime_label(timestamp)


def clause_visual(opportunity, owner_icon, now_ts: int) -> dict:
    from analysis.present import clause_countdown, clause_value_gap

    player = opportunity.player
    timing = clause_countdown(opportunity.clause_locked_until, now_ts)
    gap = clause_value_gap(opportunity.clause, player.price)
    return {
        "photo": player_photo_url(player.id),
        "shield": team_shield_url(player.team_id),
        "name": player.name,
        "position": player.position_name,
        "team": player.team_name,
        "owner": opportunity.owner_name,
        "owner_icon": user_avatar_url(owner_icon, opportunity.owner_id),
        "clause": format_millions(opportunity.clause),
        "price": format_millions(player.price),
        "gap": gap["label"],
        "gap_tone": gap["tone"],
        "gap_detail": gap["detail"],
        "variation": player.price_increment,
        "remaining": timing["remaining"],
        "unlock": timing["unlock"],
        "player_id": player.id,
        "status": player.status,
        "status_info": player.status_info,
    }
