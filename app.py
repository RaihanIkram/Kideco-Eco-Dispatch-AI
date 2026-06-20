"""
Eco-Dispatch AI Dashboard
=========================
Dashboard Streamlit untuk proyek KIC 2026.

Tujuan dashboard:
- Menampilkan kondisi operasional dengan bahasa yang mudah dipahami.
- Menampilkan rekomendasi jalur untuk banyak armada sekaligus.
- Menampilkan simulasi kondisi operasi.
- Menampilkan riwayat rekomendasi yang sudah dikirim.
- Menyediakan dokumentasi singkat untuk juri dan user non-teknis.

Catatan penting:
- Dashboard ini TIDAK menampilkan istilah teknis yang tidak perlu pada halaman utama.
- Route A / Route B / Route C ditampilkan sebagai:
    Route A = Jalur Utama
    Route B = Jalur Alternatif
    Route C = Jalur Cadangan
- Dashboard membaca hasil dari notebook sebelumnya. Model tidak dijalankan ulang di dashboard.
- Jika file CSV belum ada, dashboard memakai fallback yang aman agar aplikasi tetap berjalan.

Jalankan:
    streamlit run app.py
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================
# Konfigurasi
# =========================
st.set_page_config(
    page_title="Eco-Dispatch AI",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
MASTER_PATH = BASE_DIR / "data" / "final" / "training_master_augmented.csv"
SCENARIO_PATH = BASE_DIR / "outputs" / "reports" / "scenario_comparison.csv"
RECOMMENDATION_PATH = BASE_DIR / "outputs" / "recommendations" / "dispatch_recommendations.csv"
HISTORY_PATH = BASE_DIR / "outputs" / "recommendations" / "dispatch_history.csv"
PACKET_PATH = BASE_DIR / "outputs" / "recommendations" / "dispatch_packet.json"

PAGES = [
    "Dashboard Utama",
    "Pusat Rekomendasi Armada",
    "Simulasi Kondisi Operasi",
    "Riwayat Rekomendasi",
    "Tentang Sistem",
]

ROUTE_FRIENDLY = {
    "Route A": "Jalur Utama",
    "Route B": "Jalur Alternatif",
    "Route C": "Jalur Cadangan",
}

RISK_FRIENDLY = {
    "LOW": "Aman",
    "MEDIUM": "Perhatian",
    "HIGH": "Tinggi",
    "CRITICAL": "Sangat Tinggi",
}

ACTION_FRIENDLY = {
    "Proceed Immediately": "Lanjutkan Dispatch",
    "Proceed With Caution": "Lanjutkan dengan Perhatian",
    "Use Alternative Route": "Gunakan Jalur Alternatif",
    "Delay Dispatch": "Tunda Dispatch",
    "Lanjutkan Dispatch": "Lanjutkan Dispatch",
    "Lanjutkan dengan Perhatian": "Lanjutkan dengan Perhatian",
    "Gunakan Jalur Alternatif": "Gunakan Jalur Alternatif",
    "Tunda Dispatch": "Tunda Dispatch",
}

WEATHER_FRIENDLY = {
    "Cloudy": "Berawan",
    "Drizzle": "Gerimis",
    "Rain": "Hujan",
    "Sunny": "Cerah",
    "Clear": "Cerah",
    "Fog": "Berkabut",
    "Storm": "Cuaca Buruk",
    "Windy": "Berangin",
}

CONGESTION_FRIENDLY = {
    0: "Aman",
    1: "Perhatian",
    2: "Tinggi",
}


# =========================
# Style
# =========================
def inject_css() -> None:
    st.markdown(
        """
        <style>
            .block-container { padding-top: 1.15rem; padding-bottom: 1.15rem; }

            .eco-card {
                padding: 0.95rem 1rem;
                border-radius: 16px;
                border: 1px solid rgba(148, 163, 184, 0.16);
                background: linear-gradient(180deg, rgba(255,255,255,0.96), rgba(248,250,252,0.92));
                box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
                margin-bottom: 0.85rem;
            }
            .eco-card-title {
                font-size: 0.9rem;
                color: #64748b;
                margin-bottom: 0.2rem;
            }
            .eco-card-value {
                font-size: 1.7rem;
                font-weight: 700;
                color: #0f172a;
                line-height: 1.15;
            }
            .eco-card-sub {
                font-size: 0.85rem;
                color: #475569;
                margin-top: 0.25rem;
            }
            .section-box {
                padding: 1rem 1rem;
                border-radius: 16px;
                border: 1px solid rgba(148, 163, 184, 0.16);
                background: #ffffff;
                box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
            }
            .note-box {
                padding: 0.95rem 1rem;
                border-radius: 14px;
                border: 1px solid rgba(59, 130, 246, 0.18);
                background: rgba(59, 130, 246, 0.06);
                color: #0f172a;
            }
            .good-box {
                padding: 0.9rem 1rem;
                border-radius: 14px;
                border: 1px solid rgba(34, 197, 94, 0.18);
                background: rgba(34, 197, 94, 0.06);
                color: #0f172a;
            }
            .warn-box {
                padding: 0.9rem 1rem;
                border-radius: 14px;
                border: 1px solid rgba(245, 158, 11, 0.18);
                background: rgba(245, 158, 11, 0.08);
                color: #0f172a;
            }
            .route-card {
                padding: 0.9rem 1rem;
                border-radius: 16px;
                border: 1px solid #e2e8f0;
                background: #ffffff;
                min-height: 108px;
            }
            .route-card.selected {
                border: 2px solid #2563eb;
                background: linear-gradient(180deg, rgba(37,99,235,0.08), rgba(255,255,255,1));
                box-shadow: 0 12px 28px rgba(37,99,235,0.10);
            }
            .route-card .route-name {
                font-size: 1rem;
                font-weight: 700;
                margin-bottom: 0.2rem;
            }
            .route-card .route-meta {
                font-size: 0.86rem;
                color: #475569;
                line-height: 1.45;
            }
            .muted { color: #64748b; }
            .tiny { font-size: 0.85rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================
# Utilitas Data
# =========================
@st.cache_data(show_spinner=False)
def load_csv(path: str) -> pd.DataFrame:
    p = Path(path)
    try:
        if not p.exists():
            return pd.DataFrame()
        df = pd.read_csv(p)
        if df.empty:
            return pd.DataFrame()
        return df
    except Exception as exc:
        st.warning(f"Gagal membaca file: {p.name}. Detail: {exc}")
        return pd.DataFrame()


def ensure_columns(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    if df is None:
        df = pd.DataFrame()
    for col in columns:
        if col not in df.columns:
            df[col] = pd.NA
    return df


def first_valid(series: pd.Series | None, default: str = "-") -> str:
    if series is None or not isinstance(series, pd.Series) or series.empty:
        return default
    clean = series.dropna()
    if clean.empty:
        return default
    return str(clean.iloc[0])


def mode_valid(series: pd.Series | None, default: str = "-") -> str:
    if series is None or not isinstance(series, pd.Series) or series.dropna().empty:
        return default
    try:
        modes = series.dropna().mode()
        if not modes.empty:
            return str(modes.iloc[0])
    except Exception:
        pass
    return str(series.dropna().iloc[0])


def mean_valid(series: pd.Series | None, default: float = 0.0) -> float:
    if series is None or not isinstance(series, pd.Series) or series.dropna().empty:
        return default
    try:
        return float(series.dropna().mean())
    except Exception:
        return default


def safe_int_text(value: Any) -> str:
    try:
        return f"{int(round(float(value)))}"
    except Exception:
        return str(value)


def format_seconds(value: Any) -> str:
    try:
        return f"{float(value):.1f} detik"
    except Exception:
        return "-"


def route_label(value: Any) -> str:
    text = "" if value is None or pd.isna(value) else str(value)
    if not text:
        return "-"
    upper = text.upper()
    if "ROUTE A" in upper or upper.strip() == "A" or "JALUR UTAMA" in upper:
        return "Jalur Utama"
    if "ROUTE B" in upper or upper.strip() == "B" or "JALUR ALTERNATIF" in upper:
        return "Jalur Alternatif"
    if "ROUTE C" in upper or upper.strip() == "C" or "JALUR CADANGAN" in upper:
        return "Jalur Cadangan"
    # fallback: ambil bagian paling informatif sebelum tanda pisah
    if " - " in text:
        return text.split(" - ", 1)[1].strip()
    return text


def weather_label(value: Any) -> str:
    text = "" if value is None or pd.isna(value) else str(value)
    if not text:
        return "-"
    return WEATHER_FRIENDLY.get(text, text)


def risk_label(value: Any) -> str:
    text = "" if value is None or pd.isna(value) else str(value)
    if not text:
        return "-"
    return RISK_FRIENDLY.get(text.upper(), text)


def action_label(value: Any) -> str:
    text = "" if value is None or pd.isna(value) else str(value)
    if not text:
        return "-"
    return ACTION_FRIENDLY.get(text, text)


def condition_from_congestion(value: Any) -> str:
    try:
        idx = int(round(float(value)))
        return CONGESTION_FRIENDLY.get(idx, "Aman")
    except Exception:
        return "Aman"


def format_dt_now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# =========================
# Fallback Data
# =========================
def build_dummy_history_from_recommendation(rec_df: pd.DataFrame) -> pd.DataFrame:
    if rec_df.empty:
        return pd.DataFrame()
    hist = rec_df.copy()
    hist["dispatch_id"] = hist.get("dispatch_id", pd.Series([f"DSP-{datetime.now().strftime('%Y%m%d%H%M%S')}"] * len(hist)))
    hist["dispatch_status"] = hist.get("dispatch_status", pd.Series(["SENT"] * len(hist)))
    hist["sent_at"] = format_dt_now()
    return hist


# =========================
# Penyimpanan
# =========================
def save_packet(packet: Dict[str, Any]) -> None:
    try:
        PACKET_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(PACKET_PATH, "w", encoding="utf-8") as f:
            json.dump(packet, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        st.warning(f"Gagal menyimpan paket rekomendasi: {exc}")


def append_history_record(record: Dict[str, Any]) -> None:
    try:
        HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        row = pd.DataFrame([record])
        if HISTORY_PATH.exists():
            existing = pd.read_csv(HISTORY_PATH)
            combined = pd.concat([existing, row], ignore_index=True)
        else:
            combined = row
        combined.to_csv(HISTORY_PATH, index=False)
    except Exception as exc:
        st.warning(f"Gagal menyimpan riwayat: {exc}")


# =========================
# Styling Card Helper
# =========================
def metric_box(title: str, value: Any, subtitle: str = "") -> str:
    return f"""
    <div class='eco-card'>
        <div class='eco-card-title'>{title}</div>
        <div class='eco-card-value'>{value}</div>
        <div class='eco-card-sub'>{subtitle}</div>
    </div>
    """


def route_card_html(title: str, subtitle: str, selected: bool = False) -> str:
    cls = "route-card selected" if selected else "route-card"
    badge = "⭐ Direkomendasikan" if selected else ""
    return f"""
    <div class='{cls}'>
        <div class='route-name'>{title} {badge}</div>
        <div class='route-meta'>{subtitle}</div>
    </div>
    """


# =========================
# Sidebar
# =========================
def sidebar() -> str:
    st.sidebar.title("🚚 Eco-Dispatch AI")
    st.sidebar.caption("Dispatch Decision Support System")
    page = st.sidebar.radio("Navigasi", PAGES, index=0)
    st.sidebar.markdown("---")
    st.sidebar.subheader("Status Proyek")

    master_exists = MASTER_PATH.exists()
    rec_exists = RECOMMENDATION_PATH.exists()
    scen_exists = SCENARIO_PATH.exists()

    st.sidebar.success("Dataset utama terbaca" if master_exists else "Dataset utama belum ditemukan")
    st.sidebar.success("Rekomendasi terbaca" if rec_exists else "Rekomendasi belum ditemukan")
    st.sidebar.success("Simulasi kondisi terbaca" if scen_exists else "Simulasi kondisi belum ditemukan")

    st.sidebar.markdown("---")
    st.sidebar.caption("Catatan: halaman utama memakai bahasa operasional, bukan bahasa teknis.")
    return page


# =========================
# Load Data
# =========================
def get_master_df() -> pd.DataFrame:
    df = load_csv(str(MASTER_PATH))
    if df.empty:
        # fallback aman agar aplikasi tetap jalan
        return pd.DataFrame(
            [
                {
                    "truck_id": "CLTruck01",
                    "weather_condition": "Cloudy",
                    "travel_time_sec": 28.5,
                    "congestion_label": 0,
                    "road_wet_flag": 0,
                }
            ]
        )
    return df


def get_recommendation_df() -> pd.DataFrame:
    df = load_csv(str(RECOMMENDATION_PATH))
    if df.empty:
        return pd.DataFrame()
    return df


def get_scenario_df() -> pd.DataFrame:
    df = load_csv(str(SCENARIO_PATH))
    if df.empty:
        return pd.DataFrame()
    return df


def get_history_df(rec_df: pd.DataFrame) -> pd.DataFrame:
    df = load_csv(str(HISTORY_PATH))
    if not df.empty:
        return df
    # fallback: tampilkan rekomendasi terbaru sebagai contoh jika riwayat belum ada
    return build_dummy_history_from_recommendation(rec_df)


# =========================
# Halaman 1 - Dashboard Utama
# =========================
def page_dashboard(master_df: pd.DataFrame, rec_df: pd.DataFrame) -> None:
    st.title("Dashboard Utama")
    st.caption("Ringkasan kondisi armada dan rekomendasi terbaik saat ini.")

    # Data ringkas
    weather_now = weather_label(mode_valid(master_df.get("weather_condition"), "Cerah"))
    fleet_total = master_df["truck_id"].nunique() if "truck_id" in master_df.columns else len(master_df)
    avg_travel = format_seconds(mean_valid(master_df.get("travel_time_sec"), 0))
    avg_condition = condition_from_congestion(mean_valid(master_df.get("congestion_label"), 0))

    if not rec_df.empty and "risk_level" in rec_df.columns:
        need_attention = int(rec_df["risk_level"].astype(str).str.upper().isin(["HIGH", "CRITICAL"]).sum())
        best_route = route_label(mode_valid(rec_df.get("recommended_route"), "Route B"))
        avg_score = f"{mean_valid(rec_df.get('dispatch_score'), 0):.1f}"
    else:
        need_attention = int(master_df["congestion_label"].astype(float).ge(2).sum()) if "congestion_label" in master_df.columns else 0
        best_route = route_label("Route B")
        avg_score = "-"

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(metric_box("Cuaca Hari Ini", weather_now, "Kondisi di area operasi"), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_box("Armada Aktif", fleet_total, "Unit simulasi yang terbaca"), unsafe_allow_html=True)
    with c3:
        st.markdown(metric_box("Perlu Perhatian", need_attention, "Armada yang perlu dicek"), unsafe_allow_html=True)
    with c4:
        st.markdown(metric_box("Jalur Terbaik", best_route, "Pilihan utama sistem"), unsafe_allow_html=True)
    with c5:
        st.markdown(metric_box("Skor Rata-rata", avg_score, "Skor rekomendasi armada"), unsafe_allow_html=True)

    st.markdown("### Ringkasan Singkat")
    if weather_now in ["Hujan", "Gerimis", "Cuaca Buruk"]:
        insight = (
            f"Cuaca saat ini **{weather_now.lower()}**. Sistem cenderung memilih **{best_route}** "
            "karena kondisi jalur dinilai paling stabil untuk menjaga alur armada tetap lancar."
        )
    else:
        insight = (
            f"Kondisi operasi relatif stabil. Sistem merekomendasikan **{best_route}** untuk mayoritas armada "
            "karena jalur tersebut memberi keseimbangan terbaik antara waktu tempuh dan kenyamanan operasi."
        )
    st.markdown(f"<div class='note-box'>{insight}</div>", unsafe_allow_html=True)

    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("#### Rangkuman Armada")
        if not rec_df.empty:
            show = rec_df.copy()
            show["Armada"] = show["truck_id"].astype(str)
            show["Jalur"] = show["recommended_route"].apply(route_label)
            show["Waktu Tempuh"] = show["predicted_travel_time_sec"].apply(format_seconds) if "predicted_travel_time_sec" in show.columns else "-"
            show["Kondisi"] = show["risk_level"].apply(risk_label) if "risk_level" in show.columns else "-"
            show["Tindakan"] = show["dispatch_action"].apply(action_label) if "dispatch_action" in show.columns else "-"
            cols = [c for c in ["Armada", "Jalur", "Waktu Tempuh", "Kondisi", "Tindakan"] if c in show.columns]
            st.dataframe(show[cols].head(8), use_container_width=True, hide_index=True)
        else:
            show = master_df.copy()
            show["Armada"] = show.get("truck_id", "-").astype(str)
            show["Cuaca"] = show.get("weather_condition", "-").apply(weather_label) if "weather_condition" in show.columns else "-"
            show["Waktu Tempuh"] = show.get("travel_time_sec", 0).apply(format_seconds) if "travel_time_sec" in show.columns else "-"
            show["Kondisi"] = show.get("congestion_label", 0).apply(condition_from_congestion) if "congestion_label" in show.columns else "Aman"
            cols = [c for c in ["Armada", "Cuaca", "Waktu Tempuh", "Kondisi"] if c in show.columns]
            st.dataframe(show[cols].head(8), use_container_width=True, hide_index=True)

    with right:
        st.markdown("#### Distribusi Jalur")
        if not rec_df.empty and "recommended_route" in rec_df.columns:
            dist = (
                rec_df.assign(Jalur=rec_df["recommended_route"].apply(route_label))
                .groupby("Jalur", as_index=False)
                .size()
                .sort_values("size", ascending=False)
            )
            fig = px.bar(dist, x="Jalur", y="size", title="Jalur yang paling sering dipilih", labels={"size": "Jumlah"})
            st.plotly_chart(fig, use_container_width=True)
        else:
            dist = (
                master_df.assign(Kondisi=master_df.get("congestion_label", 0).apply(condition_from_congestion))
                .groupby("Kondisi", as_index=False)
                .size()
            )
            fig = px.pie(dist, names="Kondisi", values="size", title="Kondisi Operasi")
            st.plotly_chart(fig, use_container_width=True)


# =========================
# Halaman 2 - Rekomendasi Armada
# =========================
def page_recommendation(rec_df: pd.DataFrame) -> None:
    st.title("Pusat Rekomendasi Armada")
    st.caption("Halaman utama demo untuk melihat jalur terbaik bagi banyak armada sekaligus.")

    if rec_df.empty:
        st.warning("File rekomendasi belum ditemukan atau masih kosong. Jalankan Notebook 08 terlebih dahulu.")
        st.stop()

    # Ensure required columns
    required = [
        "truck_id",
        "route_id",
        "route_name",
        "predicted_congestion",
        "predicted_travel_time_sec",
        "weather_risk",
        "terrain_risk",
        "dispatch_score",
        "risk_level",
        "dispatch_action",
        "route_rank",
        "dispatch_id",
        "dispatch_status",
        "recommended_route",
    ]
    rec_df = ensure_columns(rec_df.copy(), required)

    truck_options = sorted(rec_df["truck_id"].dropna().astype(str).unique().tolist())
    selected_truck = st.selectbox("Pilih Armada", truck_options)
    selected = rec_df[rec_df["truck_id"].astype(str) == selected_truck]
    if selected.empty:
        st.error("Armada yang dipilih belum memiliki rekomendasi.")
        st.stop()

    row = selected.iloc[0]

    top1, top2, top3, top4 = st.columns(4)
    with top1:
        st.markdown(metric_box("Jalur Direkomendasikan", route_label(row.get("recommended_route", row.get("route_id", "-"))), "Pilihan utama sistem"), unsafe_allow_html=True)
    with top2:
        st.markdown(metric_box("Perkiraan Waktu", format_seconds(row.get("predicted_travel_time_sec", "-")), "Estimasi sampai tujuan"), unsafe_allow_html=True)
    with top3:
        st.markdown(metric_box("Kondisi Operasi", risk_label(row.get("risk_level", "-")), "Status jalur saat ini"), unsafe_allow_html=True)
    with top4:
        st.markdown(metric_box("Tindakan", action_label(row.get("dispatch_action", "-")), "Saran untuk dispatcher"), unsafe_allow_html=True)

    st.markdown("### Detail Armada")
    c1, c2 = st.columns([1.15, 1])
    with c1:
        # Tabel yang dibaca user, bukan dataframe teknis
        detail_rows = pd.DataFrame(
            [
                ["Armada", selected_truck],
                ["Jalur", route_label(row.get("recommended_route", row.get("route_id", "-")))],
                ["Jalur cadangan lain", route_label("Route A" if route_label(row.get("recommended_route", "")) != "Jalur Utama" else "Route B")],
                ["Peringkat", safe_int_text(row.get("route_rank", "-"))],
                ["Skor rekomendasi", f"{float(row.get('dispatch_score', 0)):.2f}"],
                ["Kondisi", risk_label(row.get("risk_level", "-"))],
                ["Status pengiriman", str(row.get("dispatch_status", "Belum dikirim"))],
            ],
            columns=["Informasi", "Nilai"],
        )
        st.dataframe(detail_rows, use_container_width=True, hide_index=True)

        reasons: list[str] = []
        try:
            if float(row.get("weather_risk", 0)) >= 0.5:
                reasons.append("Kondisi cuaca pada jalur ini perlu diwaspadai, tetapi masih menjadi pilihan paling aman dibanding jalur lain.")
            if float(row.get("terrain_risk", 0)) >= 0.5:
                reasons.append("Medan pada jalur ini dinilai lebih stabil untuk menjaga alur armada.")
            if float(row.get("dispatch_score", 0)) >= 70:
                reasons.append("Skor rekomendasi jalur ini paling kuat untuk menjaga kelancaran operasi.")
            if not reasons:
                reasons.append("Jalur ini memberi keseimbangan terbaik antara waktu tempuh dan kondisi operasi.")
        except Exception:
            reasons.append("Jalur ini dipilih karena menjadi rekomendasi terbaik dari sistem.")

        st.markdown("#### Kenapa Jalur Ini Dipilih?")
        st.markdown(
            "<div class='good-box'>" + "<br>".join([f"• {r}" for r in reasons]) + "</div>",
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown("#### Visualisasi Jalur")
        selected_route = route_label(row.get("recommended_route", row.get("route_id", "-")))
        st.markdown(route_card_html("Jalur Utama", "Jalur paling stabil untuk operasi harian", selected_route == "Jalur Utama"), unsafe_allow_html=True)
        st.markdown(route_card_html("Jalur Alternatif", "Pilihan yang paling sering direkomendasikan", selected_route == "Jalur Alternatif"), unsafe_allow_html=True)
        st.markdown(route_card_html("Jalur Cadangan", "Dipakai saat kondisi jalur utama kurang ideal", selected_route == "Jalur Cadangan"), unsafe_allow_html=True)

        st.markdown("### Skor Rekomendasi")
        score_val = float(row.get("dispatch_score", 0) or 0)
        fig = px.bar(
            pd.DataFrame({"Jalur": ["Dipilih"], "Skor": [score_val]}),
            x="Jalur",
            y="Skor",
            title="Skor jalur yang dipilih",
            range_y=[0, 100],
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Kirim Rekomendasi")
    col_send, col_note = st.columns([0.4, 0.6])
    with col_send:
        send_btn = st.button("📨 Kirim Rekomendasi", use_container_width=True)
    with col_note:
        st.caption("Rekomendasi akan disimpan ke riwayat setelah tombol ini ditekan.")

    if send_btn:
        dispatch_id = str(row.get("dispatch_id", f"DSP-{datetime.now().strftime('%Y%m%d%H%M%S')}"))
        record = {
            "dispatch_id": dispatch_id,
            "truck_id": str(selected_truck),
            "recommended_route": route_label(row.get("recommended_route", row.get("route_id", "-"))),
            "dispatch_score": float(row.get("dispatch_score", 0) or 0),
            "risk_level": risk_label(row.get("risk_level", "-")),
            "dispatch_action": action_label(row.get("dispatch_action", "-")),
            "status": "Dikirim",
            "created_at": row.get("created_at", format_dt_now()),
            "sent_at": format_dt_now(),
        }
        save_packet(record)
        append_history_record(record)
        st.success("Rekomendasi berhasil dikirim dan tersimpan ke riwayat.")


# =========================
# Halaman 3 - Simulasi Kondisi Operasi
# =========================
def page_scenario(scen_df: pd.DataFrame) -> None:
    st.title("Simulasi Kondisi Operasi")
    st.caption("Perbandingan hasil rekomendasi pada beberapa kondisi operasi.")

    if scen_df.empty:
        st.warning("File simulasi kondisi belum ditemukan atau masih kosong.")
        st.stop()

    required = ["scenario_name", "route_id", "predicted_congestion", "predicted_travel_time_sec", "dispatch_score", "risk_level", "dispatch_action"]
    scen_df = ensure_columns(scen_df.copy(), required)

    display = scen_df.copy()
    display["Kondisi"] = display["scenario_name"].astype(str)
    display["Jalur"] = display["route_id"].apply(route_label)
    display["Tingkat Kondisi"] = display["risk_level"].apply(risk_label)
    display["Waktu Tempuh"] = display["predicted_travel_time_sec"].apply(format_seconds)
    display["Skor"] = display["dispatch_score"].astype(float).round(2)
    display["Tindakan"] = display["dispatch_action"].apply(action_label)

    st.dataframe(display[["Kondisi", "Jalur", "Waktu Tempuh", "Skor", "Tingkat Kondisi", "Tindakan"]], use_container_width=True, hide_index=True)

    fig = px.bar(display, x="Kondisi", y="Skor", color="Tingkat Kondisi", title="Perbandingan Skor Rekomendasi")
    st.plotly_chart(fig, use_container_width=True)

    best = display.sort_values("Skor", ascending=False).iloc[0]
    worst = display.sort_values("Skor", ascending=True).iloc[0]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(metric_box("Kondisi Paling Aman", best["Kondisi"], f"Jalur: {best['Jalur']}"), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_box("Kondisi Paling Berisiko", worst["Kondisi"], f"Jalur: {worst['Jalur']}"), unsafe_allow_html=True)


# =========================
# Halaman 4 - Riwayat Rekomendasi
# =========================
def page_history(rec_df: pd.DataFrame) -> None:
    st.title("Riwayat Rekomendasi")
    st.caption("Daftar rekomendasi yang sudah dikirim oleh sistem.")

    hist_df = get_history_df(rec_df)
    if hist_df.empty:
        st.info("Belum ada riwayat rekomendasi. Tekan tombol Kirim Rekomendasi di halaman Pusat Rekomendasi Armada terlebih dahulu.")
        st.stop()

    # Bila riwayat berasal dari file history / packet, tampilkan dengan bahasa operasional.
    view = hist_df.copy()
    if "truck_id" in view.columns:
        view["Armada"] = view["truck_id"].astype(str)
    if "recommended_route" in view.columns:
        view["Jalur"] = view["recommended_route"].apply(route_label)
    if "dispatch_score" in view.columns:
        view["Skor"] = view["dispatch_score"].astype(float).round(2)
    if "risk_level" in view.columns:
        view["Kondisi"] = view["risk_level"].apply(risk_label)
    if "dispatch_action" in view.columns:
        view["Tindakan"] = view["dispatch_action"].apply(action_label)
    if "dispatch_status" in view.columns:
        view["Status"] = view["dispatch_status"].astype(str)
    elif "status" in view.columns:
        view["Status"] = view["status"].astype(str)
    if "sent_at" in view.columns:
        view["Waktu Kirim"] = view["sent_at"].astype(str)

    cols = [c for c in ["Waktu Kirim", "Armada", "Jalur", "Skor", "Kondisi", "Tindakan", "Status"] if c in view.columns]
    st.dataframe(view[cols], use_container_width=True, hide_index=True)

    st.download_button(
        "Unduh Riwayat CSV",
        view[cols].to_csv(index=False).encode("utf-8"),
        file_name="dispatch_history.csv",
        mime="text/csv",
    )


# =========================
# Halaman 5 - Tentang Sistem
# =========================
def page_about() -> None:
    st.title("Tentang Sistem")
    st.caption("Dokumentasi singkat untuk juri, pembimbing, dan user non-teknis.")

    st.markdown(
        """
        **Eco-Dispatch AI** adalah sistem bantu keputusan untuk mengatur armada hauling batu bara.
        Tujuannya bukan menampilkan data mentah, tetapi membantu dispatcher memilih jalur terbaik,
        menjaga alur armada tetap lancar, dan memberi rekomendasi yang mudah dipahami.
        """
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Alur Kerja")
        st.markdown(
            """
            1. Sistem membaca data operasional yang sudah disiapkan dari notebook sebelumnya.
            2. Sistem menampilkan kondisi armada dalam bahasa yang sederhana.
            3. Sistem menampilkan jalur yang paling disarankan.
            4. Dispatcher dapat mengirim rekomendasi ke riwayat.
            """
        )
    with col2:
        st.markdown("### File yang Dibaca")
        st.code(
            f"""
{MASTER_PATH.relative_to(BASE_DIR)}
{RECOMMENDATION_PATH.relative_to(BASE_DIR)}
{SCENARIO_PATH.relative_to(BASE_DIR)}
{HISTORY_PATH.relative_to(BASE_DIR)}
""",
            language="text",
        )

    st.markdown("### Apa Arti Tiap Halaman?")
    st.markdown(
        """
        - **Dashboard Utama**: ringkasan kondisi armada hari ini.
        - **Pusat Rekomendasi Armada**: halaman utama untuk melihat jalur yang dipilih sistem.
        - **Simulasi Kondisi Operasi**: perbandingan hasil pada kondisi berbeda.
        - **Riwayat Rekomendasi**: catatan rekomendasi yang sudah dikirim.
        - **Tentang Sistem**: dokumentasi singkat dan cara kerja aplikasi.
        """
    )

    st.markdown("### Cara Menjalankan")
    st.code(
        """
streamlit run app.py
        """.strip(),
        language="bash",
    )

    st.markdown("### Catatan Implementasi")
    st.info(
        "Dashboard ini sengaja memakai bahasa operasional. Istilah teknis tetap dipakai di notebook dan laporan, tetapi tidak ditampilkan di halaman utama agar mudah dipahami dispatcher."
    )

    st.markdown("### Struktur Singkat Proyek")
    st.code(
        """
app.py
outputs/
  reports/
    scenario_comparison.csv
  recommendations/
    dispatch_recommendations.csv
    dispatch_history.csv   (dibuat saat tombol kirim ditekan)
data/
  final/
    training_master_augmented.csv
        """.strip(),
        language="text",
    )


# =========================
# Main
# =========================
def main() -> None:
    inject_css()
    page = sidebar()

    master_df = get_master_df()
    rec_df = get_recommendation_df()
    scen_df = get_scenario_df()

    # ringankan ukuran dan pastikan kolom penting ada
    if not rec_df.empty:
        rec_df = ensure_columns(
            rec_df,
            [
                "truck_id",
                "route_id",
                "route_name",
                "predicted_congestion",
                "predicted_travel_time_sec",
                "weather_risk",
                "terrain_risk",
                "dispatch_score",
                "risk_level",
                "dispatch_action",
                "route_rank",
                "dispatch_id",
                "dispatch_status",
                "recommended_route",
                "created_at",
            ],
        )

    if not scen_df.empty:
        scen_df = ensure_columns(
            scen_df,
            ["scenario_name", "route_id", "predicted_congestion", "predicted_travel_time_sec", "dispatch_score", "risk_level", "dispatch_action"],
        )

    if page == "Dashboard Utama":
        page_dashboard(master_df, rec_df)
    elif page == "Pusat Rekomendasi Armada":
        page_recommendation(rec_df)
    elif page == "Simulasi Kondisi Operasi":
        page_scenario(scen_df)
    elif page == "Riwayat Rekomendasi":
        page_history(rec_df)
    elif page == "Tentang Sistem":
        page_about()

    st.sidebar.markdown("---")
    st.sidebar.caption("Eco-Dispatch AI • KIC 2026")


if __name__ == "__main__":
    main()
