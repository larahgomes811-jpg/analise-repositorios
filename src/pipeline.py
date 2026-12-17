"""Coleta repositorios de um usuario do GitHub e gera um relatorio."""

import json
from pathlib import Path

import pandas as pd
import requests

USUARIO = "larahgomes811-jpg"
RAIZ = Path(__file__).resolve().parent.parent


def coletar(usuario):
    """Busca os repositorios na API publica do GitHub."""
    url = f"https://api.github.com/users/{usuario}/repos"
    resposta = requests.get(url, params={"per_page": 100}, timeout=15)
    resposta.raise_for_status()
    return resposta.json()


def analisar(repos):
    """Transforma a lista de repositorios em uma tabela resumida."""
    df = pd.DataFrame(repos)[["name", "language", "stargazers_count", "pushed_at"]]
    df["pushed_at"] = pd.to_datetime(df["pushed_at"], utc=True)
    df["dias_parado"] = (pd.Timestamp.now(tz="UTC") - df["pushed_at"]).dt.days
    df["language"] = df["language"].fillna("Sem linguagem")
    return df


def gerar_relatorio(df):
    """Devolve o texto do relatorio em Markdown."""
    por_linguagem = df.groupby("language").size().sort_values(ascending=False)
    parados = (df["dias_parado"] > 365).sum()

    linhas = [f"# Relatorio de repositorios de {USUARIO}", ""]
    linhas.append(f"- **{len(df)}** repositorios analisados")
    linhas.append(f"- **{parados}** sem commit ha mais de 1 ano")
    linhas.append("")
    linhas.append("## Repositorios por linguagem")
    linhas.append("")
    linhas.append("| Linguagem | Repositorios |")
    linhas.append("|---|---|")
    for linguagem, total in por_linguagem.items():
        linhas.append(f"| {linguagem} | {total} |")
    return "\n".join(linhas)


if __name__ == "__main__":
    repos = coletar(USUARIO)
    df = analisar(repos)
    relatorio = gerar_relatorio(df)

    (RAIZ / "outputs").mkdir(exist_ok=True)
    (RAIZ / "outputs" / "relatorio.md").write_text(relatorio, encoding="utf-8")
    print(relatorio)
