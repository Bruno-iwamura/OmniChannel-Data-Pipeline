from faker import Faker
import random
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import pymongo
import os
from dotenv import load_dotenv

load_dotenv()

client = pymongo.MongoClient(os.getenv("MONGO_URI"))
db = client["cx_database"]
collection = db["atendimentos"]

fake = Faker('pt_BR')

class AtendimentoGenerator:

    def __init__(self):
        self.funcionarios = [
            {"nome": "Ana Silva", "perfil": "Especialista"},   # Rápida e resolve tudo
            {"nome": "Bruno Costa", "perfil": "Sênior"},      # Resolve tudo, mas demora mais
            {"nome": "Carla Souza", "perfil": "Júnior"},      # Lenta e resolve pouco
            {"nome": "Diego Lima", "perfil": "Pleno"},        # Equilibrado
            {"nome": "Elena Dias", "perfil": "Estagiario"}
        ]
        self.categorias = {
            "Financeiro": {"complexidade": 3, "tempo_base": 15},
            "Dúvida Técnica": {"complexidade": 5, "tempo_base": 25},
            "Cancelamento": {"complexidade": 4, "tempo_base": 20},
            "Elogio/Sugestão": {"complexidade": 1, "tempo_base": 5}
        }
    
    def gerar_dataset(self, n_chamados = 2000):
        dados = []

        for _ in range(n_chamados):
            func = random.choice(self.funcionarios)
            cat_nome = random.choice(list(self.categorias.keys()))
            cat_info = self.categorias[cat_nome]

            multiplicador_perfil = {"Especialista": 0.7, "Sênior": 0.9, "Júnior": 1.4, "Pleno": 1.1, "Estagiario": 1.6}
            aht = cat_info['tempo_base'] * multiplicador_perfil[func['perfil']] * random.uniform(0.8, 1.2)
            
            # Lógica de Resolução (FCR)
            prob_resolucao = {"Especialista": 0.95, "Sênior": 0.90, "Júnior": 0.60, "Pleno": 0.75, "Estagiario": 0.50}
            fcr = 1 if random.random() < prob_resolucao[func['perfil']] else 0

            # Nota de Satisfação (CSAT) - Influenciada pelo FCR e AHT
            if fcr == 1:
                csat = random.choice([4, 5]) if aht < 20 else random.choice([3, 4, 5])
            else:
                csat = random.choice([1, 2, 3])

            dados.append({
                "ticket_id": fake.uuid4().split('-')[0].upper(),
                "data_atendimento": fake.date_time_this_month(),
                "funcionario": func['nome'],
                "perfil_cargo": func['perfil'],
                "categoria": cat_nome,
                "tempo_atendimento_min": round(aht, 2),
                "resolvido_primeiro_contato": fcr,
                "nota_csat": csat,
                "canal": random.choice(['Chat', 'Telefone', 'E-mail', 'WhatsApp'])
            })
        return pd.DataFrame(dados)
    
    
# --- EXECUÇÃO ---

generator = AtendimentoGenerator()
df_atendimentos = generator.gerar_dataset(4000)

# Salvar para usar depois no Docker/Postgres
dados_dict = df_atendimentos.to_dict('records')
collection.insert_many(dados_dict)
print(f"✅ {len(dados_dict)} registros enviados para o Data Lake no MongoDB!")
print(df_atendimentos.head())