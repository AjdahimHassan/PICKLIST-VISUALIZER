import io
import html
import pandas as pd
import streamlit as st

BRAND_PRIMARY = "#0ea5e9"
BRAND_SECONDARY = "#f59e0b"
BRAND_SURFACE = "#111827"
BRAND_TEXT = "#111827"

st.set_page_config(page_title="Distriprot Visualisateur de Picklists", page_icon="📦", layout="wide")

st.markdown(
    '''
    <style>
    .stApp { max-width: 100% !important; padding: 0.4rem !important; background: #f8fafc; color: #111827; }
    .stSidebar { background: #0ea5e9; color: #0ea5e9; }
    .css-1v0mbdj.edgvbvh3 > button, .stButton>button { background: #0ea5e9 !important; color: #111827 !important; border: none !important; font-weight: 700; }
    .stButton>button:hover { background: #38bdf8 !important; }
    .stTextInput>div>div>input, .stSelectbox>div>div>div>div { color: #111827; }
    .stDataFrame, .stTable { width: 100% !important; }
    .matrix-table-wrapper { width: 100%; overflow-x: auto; }
    .legend-chip { display:flex; align-items:center; gap:8px; padding:6px 10px; border-radius:999px; background:#ffffff; border:1px solid #cbd5e1; margin-bottom:5px; }
    .legend-chip span.label { font-size:13px; color:#111827; font-weight:600; }
    .legend-chip span.dot { width:14px; height:14px; border-radius:999px; display:inline-block; }
    .stAlert, .stMarkdown { color: #111827; }
    @media (max-width: 900px) {
      .matrix-table-wrapper table { font-size: 12px !important; }
      .matrix-table-wrapper th, .matrix-table-wrapper td { padding: 6px !important; }
    }
    ''',
    unsafe_allow_html=True,
)

PALETTE = [
    "#0ea5e9", "#f59e0b", "#22c55e", "#7c3aed", "#ef4444", "#006486", "#f97316", "#2563eb", "#ef4444", "#10b981", "#8b5cf6", "#fbbf24",
]

DEFAULT_DELIMITER = ";"

logo_path = "Outlook-shjai1sj.png"

header_col1, header_col2 = st.columns([1, 6])
with header_col1:
    try:
        from pathlib import Path
        if Path(logo_path).exists():
            st.image(logo_path, width=72)
        else:
            st.markdown("<div style='font-size:14px;font-weight:700;color:#111827;'>[Logo manquant]</div>", unsafe_allow_html=True)
    except Exception:
        st.markdown("<div style='font-size:14px;font-weight:700;color:#111827;'>[Logo indisponible]</div>", unsafe_allow_html=True)
with header_col2:
    st.markdown("<h1 style='margin:0;color:#111827'>Distriprot Visualisateur de Picklists</h1>", unsafe_allow_html=True)
    st.markdown("<p style='margin:3px 0 0;color:#1f2937;font-size:0.95rem;'>Importer un CSV et visualiser les recharges par produit et machine.</p>", unsafe_allow_html=True)

st.caption("Utilisez les filtres pour inclure/exclure les salles hors BF, rechercher un produit, puis téléchargez la matrice.")

@st.cache_data
def load_csv(file_bytes: bytes, sep: str) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(file_bytes), sep=sep)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    numeric_cols = ["STOCK_AT_DATE", "Capacité", "VENTES", "A Charger"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    text_cols = ["Code Machine", "Nom client", "Libellé produit", "Approvisionneur", "Info accès"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    return df


def ideal_text_color(hex_color: str) -> str:
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    luminance = (0.299 * r + 0.587 * g + 0.114 * b)
    return "#111827" if luminance > 160 else "#FFFFFF"


def build_color_map(machine_names: list[str]) -> dict[str, str]:
    machine_names = list(machine_names)
    return {machine: PALETTE[i % len(PALETTE)] for i, machine in enumerate(machine_names)}


def render_legend(color_map: dict[str, str]) -> None:
    # Placeholder; this function is no longer used, but kept for compatibility.
    pass


def render_matrix_html(matrix_df: pd.DataFrame, color_map: dict[str, str]) -> str:
    headers = []
    headers.append(
        '<th style="position:sticky;left:0;z-index:3;background:#111827;color:white;min-width:220px;padding:10px;border:1px solid #4b5563;">Produit</th>'
    )

    for machine in matrix_df.columns:
        bg = color_map.get(machine, "#374151")
        txt = ideal_text_color(bg)
        headers.append(
            f'<th style="background:{bg};color:{txt};min-width:120px;padding:10px;border:1px solid #4b5563;">{html.escape(str(machine))}</th>'
        )

    body_rows = []
    for product, row in matrix_df.iterrows():
        cells = [
            f'<td style="position:sticky;left:0;z-index:2;background:#22d3ee;color:#083344;font-weight:700;text-align:left;padding:9px 10px;border:1px solid #4b5563;white-space:nowrap;">{html.escape(str(product))}</td>'
        ]
        for machine, value in row.items():
            bg = color_map.get(machine, "#374151")
            txt = ideal_text_color(bg)
            display_value = "" if pd.isna(value) or float(value) == 0 else str(int(round(float(value))))
            cells.append(
                f'<td style="background:{bg};color:{txt};font-weight:700;text-align:center;padding:9px 10px;border:1px solid #4b5563;">{display_value}</td>'
            )
        body_rows.append(f"<tr>{''.join(cells)}</tr>")

    return f"""
    <div class="matrix-table-wrapper" style="overflow-x:auto;border:1px solid #374151;border-radius:12px;">
        <table style="border-collapse:collapse;width:100%;min-width:680px;font-size:14px;">
            <thead>
                <tr>{''.join(headers)}</tr>
            </thead>
            <tbody>
                {''.join(body_rows)}
            </tbody>
        </table>
    </div>
    """


uploaded_file = st.file_uploader("Importer un fichier CSV", type=["csv"])

with st.expander("Colonnes attendues", expanded=False):
    st.write("L'application attend au minimum : `Nom client`, `Libellé produit`, et `A Charger`.")

if uploaded_file is None:
    st.info("Importez un fichier CSV pour commencer.")
    st.stop()

raw_bytes = uploaded_file.getvalue()

try:
    df = load_csv(raw_bytes, DEFAULT_DELIMITER)
except Exception:
    df = pd.read_csv(io.BytesIO(raw_bytes))

if df.shape[1] == 1:
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes), sep=DEFAULT_DELIMITER)
    except Exception:
        pass

df = clean_dataframe(df)

required_cols = ["Nom client", "Libellé produit", "A Charger"]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"Colonnes requises manquantes : {missing}")
    st.dataframe(df.head(), use_container_width=True)
    st.stop()

st.sidebar.header("Filtres")

show_non_bf = st.sidebar.checkbox("Afficher les salles hors basic fit (non-BF)", value=True)

if "Approvisionneur" in df.columns:
    appro_list = sorted(df["Approvisionneur"].dropna().astype(str).unique().tolist())
    selected_appro = st.sidebar.multiselect("Approvisionneur", appro_list, default=appro_list)
    if selected_appro:
        df = df[df["Approvisionneur"].isin(selected_appro)]

product_search = st.sidebar.text_input("Rechercher un produit")
if product_search:
    df = df[df["Libellé produit"].str.contains(product_search, case=False, na=False)]

if not show_non_bf:
    df = df[df["Nom client"].astype(str).str.strip().str.upper().str.startswith("BF")]

machine_list = sorted(df["Nom client"].dropna().astype(str).unique().tolist())
selected_machines = st.sidebar.multiselect("Machines (Nom client)", machine_list, default=machine_list)
if selected_machines:
    df = df[df["Nom client"].isin(selected_machines)]

hide_zeros = st.sidebar.checkbox("Masquer les produits avec uniquement des 0", value=False)
show_raw = st.sidebar.checkbox("Afficher les données brutes", value=False)

pivot_df = pd.pivot_table(
    df,
    index="Libellé produit",
    columns="Nom client",
    values="A Charger",
    aggfunc="sum",
    fill_value=0,
)

pivot_df["__total__"] = pivot_df.sum(axis=1)
if hide_zeros:
    pivot_df = pivot_df[pivot_df["__total__"] > 0]
pivot_df = pivot_df.sort_values("__total__", ascending=False)

# Custom ordering: Evian first, then alphabetical by product
pivot_df = pivot_df.sort_index(key=lambda idx: idx.to_series().str.lower().apply(lambda x: (0, x) if x.startswith("evian") else (1, x)))
pivot_df = pivot_df.drop(columns="__total__")

st.subheader("Picklist - Matrice de recharge")
st.write("Lignes : **produits** | Colonnes : **Nom client** | Valeurs : **A Charger**")

st.markdown(
    """
    **Étapes d'utilisation :**
    1. Importez un fichier CSV de picklist.
    2. Filtrez par approvisionneur, sélection de machines, et salles hors BF.
    3. Recherchez un produit si nécessaire.
    4. Téléchargez la matrice de picklist.
    """,
)

if pivot_df.empty:
    st.warning("Aucune donnée après application des filtres.")
else:
    st.markdown(f"**Machines sélectionnées : {len(selected_machines)}**")
    color_map = build_color_map(list(pivot_df.columns))
    st.markdown(render_matrix_html(pivot_df, color_map), unsafe_allow_html=True)

    csv_export = pivot_df.reset_index().to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Télécharger la matrice CSV",
        data=csv_export,
        file_name="distriprot_refill_matrix.csv",
        mime="text/csv",
    )

if show_raw:
    st.subheader("Données brutes")
    st.dataframe(df, use_container_width=True, height=280)
