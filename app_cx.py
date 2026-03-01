import streamlit as st
import pandas as pd
import pymongo
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Dashboard de CX - Performance", layout="wide")

st.title("🛡️ Monitor de Performance de Atendimento")

@st.cache_data(ttl=600)
def load_data_from_mongo():
    client = pymongo.MongoClient(os.getenv("MONGO_URI"))
    db = client["cx_database"]
    collection = db["atendimentos"]
    
    # Busca todos os dados
    cursor = collection.find()
    df = pd.DataFrame(list(cursor))
    
    if not df.empty:
        # O MongoDB cria uma coluna '_id' que o Pandas/Streamlit às vezes estranha
        if '_id' in df.columns:
            df = df.drop(columns=['_id'])
            
        # Garantir os tipos (sempre importante!)
        df["nota_csat"] = pd.to_numeric(df["nota_csat"], errors='coerce')
        df["resolvido_primeiro_contato"] = pd.to_numeric(df["resolvido_primeiro_contato"], errors='coerce')
        df["tempo_atendimento_min"] = pd.to_numeric(df["tempo_atendimento_min"], errors='coerce')
        
    return df

df = load_data_from_mongo()

# Sidebar para filtros

st.sidebar.header("Filtros")
funcionario_selecionado = st.sidebar.multiselect(
    "Selecione o(s) Funcionário(s):",
    options=df["funcionario"].unique(),
    default=df["funcionario"].unique()
)

# Filtrando o dataframe
df_filtrado = df[df["funcionario"].isin(funcionario_selecionado)]

# Métricas Principais (KPIs)
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("CSAT Médio", round(df_filtrado["nota_csat"].mean(), 2))
with col2:
    st.metric("FCR (Resolução %)", f"{round(df_filtrado['resolvido_primeiro_contato'].mean() * 100, 1)}%")
with col3:
    st.metric("Tempo Médio (AHT)", f"{round(df_filtrado['tempo_atendimento_min'].mean(), 2)} min")

st.divider()

# Gráfico de Barras - Performance por Categoria
st.subheader("Tempo de Atendimento por Categoria")
chart_data = df_filtrado.groupby("categoria")["tempo_atendimento_min"].mean().sort_values()
st.bar_chart(chart_data)

st.divider()

col_inf1, col_inf2 = st.columns(2)

with col_inf1:
    st.subheader("🏆 Top 5 Performance (CSAT)")
    # Agrupa por funcionário e pega a média da nota
    ranking = df_filtrado.groupby("funcionario")["nota_csat"].mean().sort_values(ascending=False).head(5)
    st.table(ranking)

with col_inf2:
    st.subheader("💡 Insight de Eficiência")
    # Calcula a eficiência: (Resolução / Tempo Médio)
    # Quanto maior, mais rápido e resolutivo o funcionário é
    df_eficiencia = df_filtrado.groupby("funcionario").agg({
        "resolvido_primeiro_contato": "mean",
        "tempo_atendimento_min": "mean"
    })
    df_eficiencia["score_eficiencia"] = (df_eficiencia["resolvido_primeiro_contato"] / df_eficiencia["tempo_atendimento_min"]) * 100
    
    melhor_eficiencia = df_eficiencia.sort_values("score_eficiencia", ascending=False).head(1)
    st.write(f"O funcionário mais eficiente hoje é **{melhor_eficiencia.index[0]}**.")
    st.info("Eficiência calculada como a taxa de resolução dividida pelo tempo médio de atendimento.")

st.divider()
st.subheader("⚠️ Zona de Atenção - Baixo Desempenho")

# Definindo critérios de "Baixo Desempenho" (Exemplo: CSAT < 3 ou FCR < 60%)
meta_csat = 3.0
meta_fcr = 0.60

# Agrupando dados por funcionário
df_performance = df_filtrado.groupby("funcionario").agg({
    "nota_csat": "mean",
    "resolvido_primeiro_contato": "mean",
    "tempo_atendimento_min": "mean"
}).reset_index()

# Filtrando quem está abaixo das metas
df_abaixo_meta = df_performance[
    (df_performance["nota_csat"] < meta_csat) | 
    (df_performance["resolvido_primeiro_contato"] < meta_fcr)
].sort_values(by="nota_csat")

if not df_abaixo_meta.empty:
    col_warn1, col_warn2 = st.columns([1, 2])
    
    with col_warn1:
        st.error(f"Encontrados {len(df_abaixo_meta)} funcionários abaixo da meta.")
        for _, row in df_abaixo_meta.iterrows():
            st.write(f"❌ **{row['funcionario']}**")
            st.caption(f"CSAT: {row['nota_csat']:.2f} | FCR: {row['resolvido_primeiro_contato']*100:.1f}%")
    
    with col_warn2:
        # Gráfico comparativo de quem precisa de ajuda
        st.write("Visualização de Gaps de Performance")
        st.bar_chart(df_abaixo_meta.set_index("funcionario")[["nota_csat", "resolvido_primeiro_contato"]])
else:
    st.success("🎉 Parabéns! Todos os funcionários filtrados estão acima das metas mínimas.")

# --- DICA EXTRA: Expander para análise individual ---
with st.expander("🔍 Detalhes para Feedback"):
    func_feedback = st.selectbox("Selecione um funcionário para ver pontos de melhoria:", df_abaixo_meta["funcionario"])
    if func_feedback:
        dados_func = df_abaixo_meta[df_abaixo_meta["funcionario"] == func_feedback].iloc[0]
        if dados_func['nota_csat'] < meta_csat:
            st.write(f"• O CSAT de **{dados_func['nota_csat']:.2f}** indica baixa satisfação. Sugerido ouvir as gravações.")
        if dados_func['tempo_atendimento_min'] > 20:
            st.write(f"• O tempo médio (**{dados_func['tempo_atendimento_min']:.1f} min**) está acima do esperado.")

# Tabela de Dados
st.subheader("Dados Brutos")
st.dataframe(df_filtrado)

