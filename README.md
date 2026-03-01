🛡️ CX-Pulse: Real-Time Support Performance Architecture

O CX-Pulse é uma infraestrutura de dados de ponta a ponta projetada para monitorar a eficiência de operações de Customer Experience (CX). O projeto simula um ambiente real de suporte, processando métricas críticas como CSAT, FCR e AHT através de um pipeline robusto que une geração de dados sintéticos, persistência NoSQL e visualização interativa.

🚀 Diferenciais do Projeto

Diferente de dashboards estáticos, este ecossistema foca em:

Arquitetura Baseada em Documentos: Uso do MongoDB para lidar com a natureza semi-estruturada dos logs de atendimento.

Identificação de Gaps: Algoritmo de "Zona de Atenção" que cruza tempo de resposta com taxa de resolução.

Arquitetura do Sistema
Ingestão (Data Generation): Script Python utilizando a biblioteca Faker para simular milhares de interações de suporte com padrões comportamentais.

Armazenamento (Data Lake): Instância de MongoDB rodando em localmente para armazenamento persistente dos documentos JSON.

Processamento (Data Wrangling): Utilização de Pandas para limpeza de tipos, tratamento de valores nulos e cálculo de métricas derivadas (eficiência relativa).

Visualização (Business Intelligence): App Streamlit que consome o banco de dados e oferece filtros dinâmicos e análise de tendências.

Stack Técnica
Linguagem: Python 3.10+

Banco de Dados: MongoDB (NoSQL)

Visualização: Streamlit

Data Analysis: Pandas, NumPy

📊 Métricas Monitoradas
CSAT (Customer Satisfaction Score): Nível de satisfação do cliente após o contato.

FCR (First Contact Resolution): Porcentagem de problemas resolvidos no primeiro atendimento.

AHT (Average Handle Time): Tempo médio de duração de cada atendimento.

Score de Eficiência: Métrica customizada que pondera Resolução/Tempo para identificar Top Performers.

Autor: Bruno Iwamura