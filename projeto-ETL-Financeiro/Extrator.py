import pandas as pd
import requests
import sqlite3 

def buscar_cotacoes():
    """Conecta-se à API AwesomeAPI e puxa as cotações financeiras em tempo real."""
    url = "https://economia.awesomeapi.com.br/last/USD-BRL,EUR-BRL,BTC-BRL"
    resposta = requests.get(url)
    
    # O código de status 200 indica que a requisição foi bem-sucedida na internet
    if resposta.status_code == 200:
        return resposta.json()
    else:
        print(f"Erro ao conectar-se à API. Status code: {resposta.status_code}")
        return None
    
def transformar_dados(dados_brutos):
    """Transforma os dados brutos (JSON) em um DataFrame limpo do Pandas."""
    # O JSON já vem como um dicionário, então pegamos apenas os valores
    lista_moedas = list(dados_brutos.values()) 
    
    # Criamos um DataFrame a partir da lista de moedas
    df = pd.DataFrame(lista_moedas) 
    
    # Selecionamos as colunas mais relevantes
    colunas_importantes = ['code', 'codein', 'name', 'bid', 'ask', 'create_date'] 
    df = df[colunas_importantes]

    # Renomeando as colunas (Boa prática: sem espaços e sem acentos para o Banco de Dados)
    df = df.rename(columns={
        'code': 'Codigo',
        'codein': 'Codigo_Conversao',
        'name': 'Nome',
        'bid': 'Valor_Compra',
        'ask': 'Valor_Venda',
        'create_date': 'Data_Hora'
    })
    
    # Convertendo os tipos de dados (De texto para decimal e data)
    df['Valor_Compra'] = df['Valor_Compra'].astype(float).round(2)
    df['Valor_Venda'] = df['Valor_Venda'].astype(float).round(2)
    df['Data_Hora'] = pd.to_datetime(df['Data_Hora'], format='%Y-%m-%d %H:%M:%S')
    
    return df

def salvar_no_banco(df, nome_banco="cotacoes.db"):
    """Guarda o DataFrame limpo em um banco de dados relacional SQLite."""
    print(f"3. Salvando os dados no banco de dados '{nome_banco}'...")

    # O 'with' garante que a base de dados é fechada com segurança após o uso
    with sqlite3.connect(nome_banco) as conn:
        # if_exists='append' garante que não apagamos os dados dos dias anteriores!
        df.to_sql("historico_cotacoes", conn, if_exists="append", index=False)

    print("-> Dados salvos com sucesso!")

def main():
    print("--- INICIANDO PIPELINE DE DADOS FINANCEIROS ---")
    
    print("1. Extraindo dados da internet...")
    dados_brutos = buscar_cotacoes()
    
    if dados_brutos:
        print("2. Transformando os dados com Pandas...")
        df_limpo = transformar_dados(dados_brutos)
        
        # Chamamos a função para guardar os dados finais
        salvar_no_banco(df_limpo)
        
        print("--- PROCESSO ETL FINALIZADO COM SUCESSO! ---")

if __name__ == "__main__":
    main()