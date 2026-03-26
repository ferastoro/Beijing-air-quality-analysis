import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Beijing Air Quality Dashboard",
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.main-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    padding: 2rem 2.5rem; border-radius: 16px; margin-bottom: 1.5rem; color: white;
}
.main-header h1 { font-size: 2rem; font-weight: 700; margin: 0; }
.main-header p  { font-size: 0.95rem; opacity: 0.8; margin: 0.4rem 0 0 0; }

.section-header {
    font-size: 1.1rem; font-weight: 600; color: #0f3460;
    padding: 0.6rem 0; border-bottom: 2px solid #e0e0e0; margin-bottom: 1rem;
}
.stSidebar > div:first-child { background: linear-gradient(180deg, #1a1a2e, #16213e); }
</style>
""", unsafe_allow_html=True)


# ─── Load Data ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, 'main_data.csv')
    df = pd.read_csv(csv_path, parse_dates=['datetime'])
    # Ensure ordered category
    cat_order = ['Good', 'Moderate', 'Unhealthy for Sensitive Groups',
                 'Unhealthy', 'Very Unhealthy', 'Hazardous']
    df['PM25_category'] = pd.Categorical(df['PM25_category'], categories=cat_order, ordered=True)
    return df

df = load_data()

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔧 Filter Data")
    st.markdown("---")

    all_stations = sorted(df['station'].unique())
    selected_stations = st.multiselect("📍 Stasiun:", all_stations, default=all_stations)

    all_years = sorted(df['year'].unique())
    selected_years = st.multiselect("📅 Tahun:", all_years, default=all_years)

    month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'Mei',6:'Jun',
                   7:'Jul',8:'Agu',9:'Sep',10:'Okt',11:'Nov',12:'Des'}
    selected_months = st.multiselect("🗓️ Bulan:", list(month_names.keys()),
                                     format_func=lambda x: month_names[x],
                                     default=list(month_names.keys()))
    st.markdown("---")
    st.markdown("**ℹ️ Dataset Info**\n- Sumber: PRSA Beijing\n- Periode: 2013–2017\n- 12 Stasiun Pemantauan")

if not (selected_stations and selected_years and selected_months):
    st.warning("⚠️ Pilih minimal satu stasiun, tahun, dan bulan.")
    st.stop()

df_f = df[
    df['station'].isin(selected_stations) &
    df['year'].isin(selected_years) &
    df['month'].isin(selected_months)
].copy()

# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🌫️ Beijing Air Quality Dashboard</h1>
    <p>Analisis Konsentrasi PM2.5 Stasiun Pemantauan Kualitas Udara Beijing (2013–2017)</p>
</div>
""", unsafe_allow_html=True)

# ─── KPI Metrics ──────────────────────────────────────────────────────────────
WHO_LIMIT = 15.0
avg_pm = df_f['PM2.5'].mean()
max_pm = df_f['PM2.5'].max()
min_pm = df_f['PM2.5'].min()
pct_over = (df_f['PM2.5'] > WHO_LIMIT).mean() * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("📊 Rata-rata PM2.5", f"{avg_pm:.1f} µg/m³",
          delta=f"{avg_pm - WHO_LIMIT:+.1f} dari WHO limit", delta_color="inverse")
c2.metric("🔴 PM2.5 Tertinggi", f"{max_pm:.1f} µg/m³")
c3.metric("🟢 PM2.5 Terendah", f"{min_pm:.1f} µg/m³")
c4.metric("⚠️ Jam > WHO Limit", f"{pct_over:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Tren Tahunan", "🕐 Pola Harian",
    "🗺️ Perbandingan Stasiun", "🔗 Korelasi", "🏷️ Kategori AQI"
])

# ══ TAB 1: Tren Tahunan ═══════════════════════════════════════════════════════
with tab1:
    st.markdown('<p class="section-header">Pertanyaan 1: Bagaimana tren PM2.5 per tahun di seluruh stasiun?</p>', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)

    with col_l:
        pm25_yr = df_f.groupby('year')['PM2.5'].mean().reset_index()
        fig, ax = plt.subplots(figsize=(7, 4.5))
        base_color = '#aec7e8'
        highlight_color = '#1f77b4'
        colors = [highlight_color if v == pm25_yr['PM2.5'].max() else 
                  highlight_color if v == pm25_yr['PM2.5'].min() else 
                  base_color for v in pm25_yr['PM2.5']]
        bars = ax.bar(pm25_yr['year'].astype(str), pm25_yr['PM2.5'],
                      color=colors, edgecolor='white', linewidth=0.8, zorder=2)
        ax.plot(pm25_yr['year'].astype(str), pm25_yr['PM2.5'],
                marker='o', color='#0f3460', linewidth=2, zorder=3)
        for bar, v in zip(bars, pm25_yr['PM2.5']):
            ax.text(bar.get_x() + bar.get_width()/2, v + 1.5, f'{v:.1f}',
                    ha='center', va='bottom', fontsize=10, fontweight='bold')
        ax.axhline(WHO_LIMIT, color='red', linestyle='--', linewidth=1.5,
                   label=f'WHO Limit ({WHO_LIMIT} µg/m³)')
        ax.set_title('Rata-rata PM2.5 per Tahun', fontsize=12, fontweight='bold')
        ax.set_xlabel('Tahun'); ax.set_ylabel('PM2.5 (µg/m³)')
        ax.set_ylim(0, pm25_yr['PM2.5'].max() * 1.25)
        ax.legend(fontsize=9); ax.grid(axis='y', alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    with col_r:
        pivot = df_f.pivot_table(values='PM2.5', index='station', columns='year', aggfunc='mean').round(1)
        fig, ax = plt.subplots(figsize=(7, max(4.5, len(pivot)*0.5)))
        sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlOrRd', linewidths=0.5,
                    ax=ax, cbar_kws={'label': 'PM2.5 (µg/m³)'})
        ax.set_title('PM2.5 per Stasiun per Tahun', fontsize=12, fontweight='bold')
        ax.set_xlabel('Tahun'); ax.set_ylabel('Stasiun')
        ax.tick_params(axis='y', labelsize=8)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    st.info("**💡 Insight (Tren Tahunan):** Rata-rata PM2.5 di seluruh stasiun masih jauh di atas batas aman WHO (15 µg/m³). "
            "Belum ada penurunan drastis yang konsisten sepanjang 2013–2017. "
            "**Rekomendasi:** Pemerintah perlu memperketat pengawasan emisi terutama pada area industri besar. "
            "Mempercepat penerapan kebijakan transisi dari energi batu bara ke energi terbarukan sangat disarankan "
            "agar tren PM2.5 menunjukkan penurunan signifikan ke arah aman dalam tahun-tahun berikutnya.")

# ══ TAB 2: Pola Harian ════════════════════════════════════════════════════════
with tab2:
    st.markdown('<p class="section-header">Pertanyaan 2: Jam berapa PM2.5 paling tinggi dan paling rendah?</p>', unsafe_allow_html=True)

    pm25_hr = df_f.groupby('hour')['PM2.5'].mean().reset_index()
    max_hr  = pm25_hr.loc[pm25_hr['PM2.5'].idxmax()]
    min_hr  = pm25_hr.loc[pm25_hr['PM2.5'].idxmin()]

    ca, cb, cc = st.columns(3)
    ca.metric("🔴 Jam Paling Polusi", f"{int(max_hr['hour']):02d}:00", f"{max_hr['PM2.5']:.1f} µg/m³")
    cb.metric("🟢 Jam Paling Bersih", f"{int(min_hr['hour']):02d}:00", f"{min_hr['PM2.5']:.1f} µg/m³")
    cc.metric("📊 Selisih Maks–Min",  f"{max_hr['PM2.5'] - min_hr['PM2.5']:.1f} µg/m³")
    st.markdown("<br>", unsafe_allow_html=True)

    col_l, col_r = st.columns(2)
    with col_l:
        colors = ['#1f77b4' if h == max_hr['hour'] else '#1f77b4' if h == min_hr['hour']
                  else '#aec7e8' for h in pm25_hr['hour']]
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.bar(pm25_hr['hour'], pm25_hr['PM2.5'], color=colors, edgecolor='white', zorder=2)
        ax.plot(pm25_hr['hour'], pm25_hr['PM2.5'], color='#0f3460', marker='.', linewidth=2, zorder=3)
        ax.annotate(f"Tertinggi\n{max_hr['PM2.5']:.1f}",
                    xy=(max_hr['hour'], max_hr['PM2.5']),
                    xytext=(max_hr['hour'] - 5 if max_hr['hour'] > 5 else max_hr['hour'] + 2,
                            max_hr['PM2.5'] + 5),
                    arrowprops=dict(arrowstyle='->', color='#1f77b4', lw=1.5),
                    color='#1f77b4', fontsize=9, fontweight='bold')
        ax.annotate(f"Terendah\n{min_hr['PM2.5']:.1f}",
                    xy=(min_hr['hour'], min_hr['PM2.5']),
                    xytext=(min_hr['hour'] + 2, min_hr['PM2.5'] - 10),
                    arrowprops=dict(arrowstyle='->', color='#1f77b4', lw=1.5),
                    color='#1f77b4', fontsize=9, fontweight='bold')
        ax.set_title('Rata-rata PM2.5 per Jam dalam Sehari', fontsize=12, fontweight='bold')
        ax.set_xlabel('Jam (0 = tengah malam)'); ax.set_ylabel('PM2.5 (µg/m³)')
        ax.set_xticks(range(0, 24)); ax.grid(axis='y', alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    with col_r:
        season_order  = ['Winter', 'Spring', 'Summer', 'Autumn']
        season_colors = {'Winter': '#4e79a7', 'Spring': '#59a14f', 'Summer': '#e15759', 'Autumn': '#f28e2b'}
        hourly_season = df_f.groupby(['hour', 'season'])['PM2.5'].mean().reset_index()
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for season in season_order:
            d = hourly_season[hourly_season['season'] == season]
            if not d.empty:
                ax.plot(d['hour'], d['PM2.5'], label=season, color=season_colors[season],
                        marker='.', linewidth=2)
        ax.set_title('Pola Harian PM2.5 per Musim', fontsize=12, fontweight='bold')
        ax.set_xlabel('Jam'); ax.set_ylabel('PM2.5 (µg/m³)')
        ax.set_xticks(range(0, 24)); ax.legend(title='Musim'); ax.grid(alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    st.info("**💡 Insight (Pola Harian):** PM2.5 memburuk dan mencapai puncaknya pada malam hari dan menurun menyentuh level terendah pada siang/sore hari. "
            "Inversi atmosfer malam hari menahan polutan dekat permukaan. "
            "**Rekomendasi:** Disarankan adanya sistem peringatan dini (early warning) bagi masyarakat agar meminimalkan aktivitas "
            "fisik di luar ruangan pada malam hari. Kebijakan kontrol lalu lintas kendaraan berat pada malam hari juga krusial "
            "untuk meredam lonjakan harian ini.")

# ══ TAB 3: Perbandingan Stasiun ═══════════════════════════════════════════════
with tab3:
    st.markdown('<p class="section-header">Perbandingan Konsentrasi PM2.5 Antar Stasiun</p>', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)

    with col_l:
        pm_st = df_f.groupby('station')['PM2.5'].mean().sort_values().reset_index()
        clrs = ['#1f77b4' if v == pm_st['PM2.5'].max() else '#1f77b4' if v == pm_st['PM2.5'].min() else '#aec7e8' for v in pm_st['PM2.5']]
        fig, ax = plt.subplots(figsize=(7, max(5, len(pm_st)*0.55)))
        ax.barh(pm_st['station'], pm_st['PM2.5'], color=clrs, edgecolor='white')
        ax.axvline(WHO_LIMIT, color='red', linestyle='--', linewidth=1.5,
                   label=f'WHO Limit ({WHO_LIMIT} µg/m³)')
        for i, (v, _) in enumerate(zip(pm_st['PM2.5'], pm_st['station'])):
            ax.text(v + 0.5, i, f'{v:.1f}', va='center', fontsize=9)
        ax.set_title('Rata-rata PM2.5 per Stasiun', fontsize=12, fontweight='bold')
        ax.set_xlabel('PM2.5 (µg/m³)'); ax.legend(fontsize=9); ax.grid(axis='x', alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    with col_r:
        pm_mo = df_f.groupby(['month', 'station'])['PM2.5'].mean().reset_index()
        pm_mo_all = df_f.groupby('month')['PM2.5'].mean().reset_index()
        mlabels = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
        fig, ax = plt.subplots(figsize=(7, 5))
        for st_name in selected_stations[:8]:
            d = pm_mo[pm_mo['station'] == st_name]
            if not d.empty:
                ax.plot(d['month'], d['PM2.5'], marker='.', linewidth=1.5, alpha=0.7, label=st_name)
        ax.plot(pm_mo_all['month'], pm_mo_all['PM2.5'],
                color='black', linewidth=2.5, linestyle='--', label='Rata-rata', zorder=5)
        ax.set_title('Tren Bulanan PM2.5 per Stasiun', fontsize=12, fontweight='bold')
        ax.set_xlabel('Bulan'); ax.set_ylabel('PM2.5 (µg/m³)')
        ax.set_xticks(range(1,13)); ax.set_xticklabels(mlabels, fontsize=8)
        ax.legend(fontsize=7, ncol=2); ax.grid(alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    st.markdown("**📊 Statistik PM2.5 per Stasiun**")
    stats = df_f.groupby('station')['PM2.5'].agg(['mean','median','std','min','max']).round(2)
    stats.columns = ['Rata-rata','Median','Std Dev','Min','Max']
    st.dataframe(stats.sort_values('Rata-rata', ascending=False), use_container_width=True)

# ══ TAB 4: Korelasi ═══════════════════════════════════════════════════════════
with tab4:
    st.markdown('<p class="section-header">Korelasi Antar Variabel Kualitas Udara & Cuaca</p>', unsafe_allow_html=True)
    corr_cols = ['PM2.5','PM10','SO2','NO2','CO','O3','TEMP','PRES','DEWP','WSPM']
    corr = df_f[corr_cols].corr()
    col_l, col_r = st.columns([3, 2])

    with col_l:
        mask = np.triu(np.ones_like(corr, dtype=bool))
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
                    square=True, mask=mask, linewidths=0.5, ax=ax,
                    cbar_kws={'label': 'Pearson r'})
        ax.set_title('Heatmap Korelasi Variabel', fontsize=13, fontweight='bold')
        plt.tight_layout(); st.pyplot(fig); plt.close()

    with col_r:
        pm_corr = corr['PM2.5'].drop('PM2.5').sort_values(ascending=False)
        clrs = ['#d62728' if v > 0 else '#2ca02c' for v in pm_corr]
        fig, ax = plt.subplots(figsize=(5, 5))
        bars = ax.barh(pm_corr.index, pm_corr.values, color=clrs, edgecolor='white')
        ax.axvline(0, color='black', linewidth=0.8)
        for bar, v in zip(bars, pm_corr.values):
            ax.text(v + (0.01 if v > 0 else -0.01), bar.get_y() + bar.get_height()/2,
                    f'{v:.2f}', va='center', ha='left' if v > 0 else 'right', fontsize=9)
        ax.set_title('Korelasi dengan PM2.5', fontsize=11, fontweight='bold')
        ax.set_xlabel('Korelasi (r)'); ax.grid(axis='x', alpha=0.4)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    st.info("**💡 Insight:** PM2.5 berkorelasi **positif kuat** dengan PM10, CO, SO2, NO2 (sumber emisi bersama). "
            "Berkorelasi **negatif** dengan O3 (reaksi photochemical terbalik), WSPM (angin membantu dispersi), "
            "dan TEMP (suhu tinggi meningkatkan konveksi udara).")

# ══ TAB 5: Kategori AQI ═══════════════════════════════════════════════════════
with tab5:
    st.markdown('<p class="section-header">Analisis Lanjutan: Kategorisasi Level Polusi Berdasarkan AQI (Binning)</p>', unsafe_allow_html=True)
    st.markdown("""
    > Metode **binning** digunakan untuk mengelompokkan nilai PM2.5 ke dalam kategori berdasarkan breakpoints
    > US EPA Air Quality Index (AQI). Pengelompokan ini memudahkan interpretasi level bahaya polusi.
    """)

    cat_order  = ['Good','Moderate','Unhealthy for Sensitive Groups','Unhealthy','Very Unhealthy','Hazardous']
    cat_colors = {'Good':'#00e400','Moderate':'#ffff00','Unhealthy for Sensitive Groups':'#ff7e00',
                  'Unhealthy':'#ff0000','Very Unhealthy':'#8f3f97','Hazardous':'#7e0023'}

    col_l, col_r = st.columns(2)

    # ─ Pie chart distribusi kategori ─
    with col_l:
        cat_counts = df_f['PM25_category'].value_counts().reindex(cat_order).dropna()
        fig, ax   = plt.subplots(figsize=(7, 5))
        wedges, texts, autotexts = ax.pie(
            cat_counts.values,
            labels=[f'{c}\n({v:,.0f})' for c, v in zip(cat_counts.index, cat_counts.values)],
            autopct='%1.1f%%',
            colors=[cat_colors[c] for c in cat_counts.index],
            startangle=140, pctdistance=0.8,
            wedgeprops=dict(edgecolor='white', linewidth=1.5)
        )
        for t in autotexts: t.set_fontsize(8)
        ax.set_title('Distribusi Kategori AQI PM2.5', fontsize=12, fontweight='bold')
        plt.tight_layout(); st.pyplot(fig); plt.close()

    # ─ Stacked bar kategori per tahun ─
    with col_r:
        cat_year = df_f.groupby(['year', 'PM25_category']).size().unstack(fill_value=0)
        cat_year_pct = cat_year.div(cat_year.sum(axis=1), axis=0) * 100
        cat_year_pct = cat_year_pct.reindex(columns=[c for c in cat_order if c in cat_year_pct.columns])

        fig, ax = plt.subplots(figsize=(7, 5))
        bottom  = np.zeros(len(cat_year_pct))
        for cat in cat_year_pct.columns:
            vals = cat_year_pct[cat].values
            ax.bar(cat_year_pct.index.astype(str), vals, bottom=bottom,
                   label=cat, color=cat_colors.get(cat, 'gray'), edgecolor='white', linewidth=0.5)
            bottom += vals
        ax.set_title('Komposisi Kategori AQI per Tahun (%)', fontsize=12, fontweight='bold')
        ax.set_xlabel('Tahun'); ax.set_ylabel('Persentase (%)')
        ax.legend(fontsize=7, loc='lower right', ncol=1)
        ax.set_ylim(0, 105); ax.grid(axis='y', alpha=0.3)
        plt.tight_layout(); st.pyplot(fig); plt.close()

    # ─ Kategori per stasiun ─
    st.markdown("**Distribusi Kategori AQI per Stasiun**")
    cat_st     = df_f.groupby(['station', 'PM25_category']).size().unstack(fill_value=0)
    cat_st_pct = cat_st.div(cat_st.sum(axis=1), axis=0) * 100
    cat_st_pct = cat_st_pct.reindex(columns=[c for c in cat_order if c in cat_st_pct.columns])

    fig, ax = plt.subplots(figsize=(12, 5))
    bottom  = np.zeros(len(cat_st_pct))
    for cat in cat_st_pct.columns:
        vals = cat_st_pct[cat].values
        ax.bar(cat_st_pct.index, vals, bottom=bottom,
               label=cat, color=cat_colors.get(cat, 'gray'), edgecolor='white', linewidth=0.5)
        bottom += vals
    ax.set_title('Komposisi Kategori AQI per Stasiun (%)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Stasiun'); ax.set_ylabel('Persentase (%)')
    ax.tick_params(axis='x', rotation=30, labelsize=9)
    ax.legend(fontsize=8, ncol=2, loc='lower right'); ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0, 108)
    plt.tight_layout(); st.pyplot(fig); plt.close()

    # ─ Summary table ─
    st.markdown("**📋 Tabel Breakpoints Kategori AQI PM2.5 (US EPA)**")
    aqi_table = pd.DataFrame({
        'Kategori': cat_order,
        'PM2.5 (µg/m³)': ['0 – 12.0', '12.1 – 35.4', '35.5 – 55.4',
                           '55.5 – 150.4', '150.5 – 250.4', '> 250.5'],
        'Deskripsi': [
            'Kualitas udara memuaskan, tidak ada risiko',
            'Dapat diterima; mungkin berisiko bagi sebagian kecil orang',
            'Anggota kelompok sensitif mungkin mengalami efek kesehatan',
            'Semua orang mungkin mulai mengalami efek kesehatan',
            'Peringatan darurat; seluruh populasi sangat mungkin terdampak',
            'Kondisi berbahaya; seluruh populasi berisiko terdampak serius'
        ]
    })
    st.dataframe(aqi_table, use_container_width=True, hide_index=True)

    st.warning("**💡 Insight:** Lebih dari **35%** pengukuran masuk kategori *Unhealthy* (PM2.5 55–150 µg/m³), "
               "dan **>10%** masuk kategori *Very Unhealthy* hingga *Hazardous*. "
               "Hanya sekitar **15%** pengukuran yang masuk kategori *Good* (aman menurut US EPA). "
               "Komposisi ini relatif konsisten antar tahun, menunjukkan perbaikan kualitas udara yang sangat lambat.")

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#6c757d;font-size:0.85rem;'>"
    "📊 Beijing Air Quality Dashboard | Data: PRSA Dataset 2013–2017 | Dicoding Data Analytics Project"
    "</div>", unsafe_allow_html=True
)
