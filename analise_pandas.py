"""Análise financeira mensal utilizando pandas (Requisito Opcional 1).

Lê o arquivo ``transacoes.csv`` com ``pd.read_csv()``, aplica as mesmas regras
de validação da solução nativa, agrupa os dados por mês com ``groupby`` e
compara o resultado com o arquivo ``relatorio.json`` gerado pela solução nativa.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

LIMITE_SUSPEITO = 10000.00
ARQUIVO_CSV = Path("transacoes.csv")
ARQUIVO_JSON = Path("relatorio.json")


def carregar_e_limpar_pandas(caminho_csv: Path | str = ARQUIVO_CSV) -> tuple[pd.DataFrame, int, int]:
    """Carrega o CSV com pandas e descarta registros inválidos ou duplicados."""
    try:
        df = pd.read_csv(caminho_csv, dtype=str, keep_default_na=False)
    except FileNotFoundError:
        print(f"Erro: arquivo '{caminho_csv}' não encontrado.")
        return pd.DataFrame(), 0, 0

    total_lidas = len(df)

    # Normaliza espaços em branco
    for col in ("id", "data", "cliente_id", "tipo", "valor", "descricao", "categoria"):
        if col in df.columns:
            df[col] = df[col].str.strip()

    # Validação de id (inteiro positivo/numérico)
    id_numerico = pd.to_numeric(df["id"], errors="coerce")
    id_valido = df["id"].str.fullmatch(r"\d+") & id_numerico.notna()

    # Validação de cliente_id (não vazio)
    cliente_valido = df["cliente_id"].ne("")

    # Validação de data estrita no formato AAAA-MM-DD
    data_formato_valido = df["data"].str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    datas_convertidas = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    data_valida = data_formato_valido & datas_convertidas.notna()

    # Validação de tipo (credito ou debito)
    tipo_normalizado = df["tipo"].str.lower()
    tipo_valido = tipo_normalizado.isin(["credito", "debito"])

    # Validação de valor (numérico e > 0)
    valor_numerico = pd.to_numeric(df["valor"], errors="coerce")
    valor_valido = valor_numerico.notna() & (valor_numerico > 0)

    mascara_valida = id_valido & cliente_valido & data_valida & tipo_valido & valor_valido
    df_valido = df.loc[mascara_valida].copy()

    df_valido["id"] = id_numerico.loc[mascara_valida].astype(int)
    df_valido["data_dt"] = datas_convertidas.loc[mascara_valida]
    df_valido["mes"] = df_valido["data_dt"].dt.strftime("%Y-%m")
    df_valido["tipo"] = tipo_normalizado.loc[mascara_valida]
    df_valido["valor"] = valor_numerico.loc[mascara_valida].astype(float)

    # Descarta registros com ID duplicado (mantém a primeira ocorrência válida)
    df_valido = df_valido.drop_duplicates(subset=["id"], keep="first").reset_index(drop=True)

    total_validas = len(df_valido)
    total_invalidas = total_lidas - total_validas
    return df_valido, total_validas, total_invalidas


def calcular_resumo_mensal_pandas(df_valido: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Agrupa as transações válidas por mês usando ``groupby`` e calcula as métricas."""
    if df_valido.empty:
        return {}

    df_calc = df_valido.assign(
        valor_credito=df_valido["valor"].where(df_valido["tipo"] == "credito", 0.0),
        valor_debito=df_valido["valor"].where(df_valido["tipo"] == "debito", 0.0),
    )

    agrupado = (
        df_calc.groupby("mes", sort=True)
        .agg(
            quantidade=("valor", "count"),
            total_credito=("valor_credito", "sum"),
            total_debito=("valor_debito", "sum"),
            media=("valor", "mean"),
            maior_valor=("valor", "max"),
            menor_valor=("valor", "min"),
        )
        .reset_index()
    )
    agrupado["saldo"] = agrupado["total_credito"] - agrupado["total_debito"]

    resumo: dict[str, dict[str, Any]] = {}
    for _, linha in agrupado.iterrows():
        resumo[str(linha["mes"])] = {
            "quantidade": int(linha["quantidade"]),
            "total_credito": round(float(linha["total_credito"]), 2),
            "total_debito": round(float(linha["total_debito"]), 2),
            "saldo": round(float(linha["saldo"]), 2),
            "media": round(float(linha["media"]), 2),
            "maior_valor": round(float(linha["maior_valor"]), 2),
            "menor_valor": round(float(linha["menor_valor"]), 2),
        }
    return resumo


def comparar_com_nativo(
    resumo_pandas: dict[str, dict[str, Any]],
    caminho_json: Path | str = ARQUIVO_JSON,
) -> bool:
    """Compara o resumo gerado via pandas com o ``relatorio.json`` da solução nativa."""
    try:
        with open(caminho_json, encoding="utf-8") as arquivo:
            relatorio_nativo = json.load(arquivo)
    except FileNotFoundError:
        print(f"Aviso: '{caminho_json}' não encontrado. Execute primeiro a solução nativa.")
        return False

    resumo_nativo = relatorio_nativo.get("resumo_mensal", {})
    iguais = resumo_pandas == resumo_nativo

    print("===== COMPARAÇÃO: PANDAS vs SOLUÇÃO NATIVA =====")
    if iguais:
        print("Resultado: OS VALORES SÃO IDÊNTICOS em todos os meses e métricas!")
    else:
        print("Resultado: Foram encontradas divergências entre pandas e a solução nativa.")
        print("Pandas:", json.dumps(resumo_pandas, ensure_ascii=False, indent=2))
        print("Nativo:", json.dumps(resumo_nativo, ensure_ascii=False, indent=2))
    return iguais


def main() -> None:
    df_valido, validas, invalidas = carregar_e_limpar_pandas(ARQUIVO_CSV)
    print("===== ANÁLISE COM PANDAS (RO1) =====")
    print(f"Total de linhas lidas: {validas + invalidas}")
    print(f"Linhas válidas: {validas}")
    print(f"Linhas inválidas: {invalidas}\n")

    resumo_mensal = calcular_resumo_mensal_pandas(df_valido)
    tabela_resumo = pd.DataFrame.from_dict(resumo_mensal, orient="index")
    tabela_resumo.index.name = "mes"
    print(tabela_resumo.to_string())
    print()

    suspeitas = df_valido[df_valido["valor"] > LIMITE_SUSPEITO]
    print(f"Transações suspeitas (> R$ {LIMITE_SUSPEITO:,.2f}): {len(suspeitas)}")
    if not suspeitas.empty:
        print(suspeitas[["id", "cliente_id", "data", "valor"]].to_string(index=False))
    print()

    comparar_com_nativo(resumo_mensal, ARQUIVO_JSON)


if __name__ == "__main__":
    main()
