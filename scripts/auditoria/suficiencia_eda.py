"""QD-01: suficiência por pergunta sobre o CSV, sem I/O ou imputação.

Os limites decorrem do calendário da pergunta e do protocolo histórico LSTM.
São categorias de uso descritivo, nunca probabilidades ou certificação da fonte.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

APTO = "Apto para análise descritiva"
CAUTELA = "Interpretar com cautela"
NAO_CONCLUSIVO = "Não conclusivo"
CATEGORIAS = [APTO, CAUTELA, NAO_CONCLUSIVO]
ANUAL = "Comparação fevereiro–julho/2025 versus fevereiro–julho/2026"
HISTORICO = "Descrição da série histórica de 35 meses"
ADJACENTE = "Comparação entre meses adjacentes"
PREDITIVA = "Elegibilidade para avaliação preditiva principal"
REGIONAL = "Contribuição municipal à comparação regional anual"
AUXILIARES = "Indicadores dependentes de população/CNES"


def avaliar_suficiencia(matriz: pd.DataFrame, nomes: pd.Series,
                       associacao: pd.DataFrame, catalogo: pd.DataFrame):
    """Retorna tabela municipal/pergunta e tabela regional/escopo.

    ``catalogo`` informa municipios_catalogo por mesorregião. Associação tem
    índice IBGE6 e coluna mesorregiao. Não adiciona municípios à fonte.
    """
    meses = pd.period_range("2023-09", "2026-07", freq="M").astype(str).tolist()
    if not matriz.index.is_unique or not matriz.columns.is_unique:
        raise ValueError("Chaves município/mês devem ser únicas.")
    if matriz.columns.tolist() != meses:
        raise ValueError("É exigida a grade canônica de 35 meses.")
    valores = matriz.astype(float)
    if ((~np.isfinite(valores) | valores.lt(0) | valores.mod(1).ne(0)) & valores.notna()).any().any():
        raise ValueError("Quantidade observada deve ser inteira, finita e não negativa.")
    if not associacao.index.is_unique or not catalogo.index.is_unique:
        raise ValueError("Catálogo e associação devem ser unívocos.")
    regioes = associacao.reindex(matriz.index)["mesorregiao"]
    if regioes.isna().any() or not set(regioes) <= set(catalogo.index):
        raise ValueError("Associação regional incompleta.")
    if nomes.reindex(matriz.index).isna().any():
        raise ValueError("Identificação municipal incompleta.")
    periodo25 = [f"2025-{m:02}" for m in range(2, 8)]
    periodo26 = [f"2026-{m:02}" for m in range(2, 8)]
    periodo12 = periodo25 + periodo26
    completo12 = valores[periodo12].notna().all(axis=1)
    janelas = valores.notna().astype(int).T.rolling(6, min_periods=6).sum().eq(6).T
    historicas = janelas.loc[:, janelas.columns <= "2026-04"].sum(axis=1)
    linhas = []
    limite_comum = "Descreve somente a extração identificada; não certifica completude oficial, acesso ou necessidade."

    def adicionar(codigo, analise, periodo, criterio, classe, evidencia, limite, acao):
        linhas.append(dict(analise_avaliada=analise, codigo_ibge6=codigo,
                           municipio=nomes.loc[codigo], regiao=regioes.loc[codigo],
                           periodo=periodo, criterio_aplicado=criterio,
                           classificacao=classe, evidencia_objetiva=evidencia,
                           limitacao_identificada=limite,
                           encaminhamento_administrativo_recomendado=acao,
                           rastreabilidade_documental="Identidade CSV verificada; procedência antecedente declarada, sem certificação independente.",
                           validade_interpretacao="Produção administrativa; sem interpretação assistencial ou causal."))

    for codigo, serie in valores.iterrows():
        n12 = int(serie[periodo12].notna().sum())
        faltam12 = [m for m in periodo12 if pd.isna(serie[m])]
        adicionar(codigo, ANUAL, "fev–jul/2025 versus fev–jul/2026",
                  "12 valores observados nos mesmos seis meses de cada ano; nenhuma soma parcial.",
                  APTO if n12 == 12 else NAO_CONCLUSIVO,
                  f"{n12}/12 valores; ausências: {', '.join(faltam12) or 'nenhuma'}.",
                  limite_comum if n12 == 12 else "Falta valor essencial para o contraste integral. " + limite_comum,
                  "Conferir os seis pares e documentar contexto administrativo." if n12 == 12 else "Solicitar conferência das competências ausentes; suspender contraste integral.")
        n35 = int(serie.notna().sum())
        adicionar(codigo, HISTORICO, "2023-09 a 2026-07",
                  "35/35 para história integral; 1–34 permitem descrição restrita aos meses disponíveis; 0 não permite descrição.",
                  APTO if n35 == 35 else CAUTELA if n35 else NAO_CONCLUSIVO,
                  f"{n35}/35 meses observados; ausências: {', '.join(serie.index[serie.isna()]) or 'nenhuma'}.",
                  limite_comum if n35 == 35 else "História integral indisponível; não comparar somas com exposições diferentes. " + limite_comum,
                  "Descrever a coorte completa explicitando seu universo." if n35 == 35 else "Descrever apenas trechos observados e conferir lacunas; não inferir tendência integral.")
        for anterior, atual in zip(meses[:-1], meses[1:]):
            a, b = serie[anterior], serie[atual]
            disponivel = pd.notna(a) and pd.notna(b)
            classe = (APTO if a > 0 else CAUTELA) if disponivel else NAO_CONCLUSIVO
            evidencia = f"{anterior}: {a if pd.notna(a) else 'ausente'}; {atual}: {b if pd.notna(b) else 'ausente'}."
            adicionar(codigo, ADJACENTE, f"{anterior} versus {atual}",
                      "Dois valores observados em meses consecutivos; percentual exige base anterior positiva.", classe,
                      evidencia, ("Base zero: apenas diferença absoluta, percentual indefinido. " if disponivel and a == 0 else "") + limite_comum,
                      "Conferir par e contexto de processamento." if disponivel else "Obter o valor ausente; não atravessar lacunas nem calcular variação.")
        teste = bool(serie[periodo26].notna().all())
        nj = int(historicas.loc[codigo])
        classe = APTO if teste and nj >= 8 else CAUTELA if teste else NAO_CONCLUSIVO
        adicionar(codigo, PREDITIVA, "Janelas até 2026-04; entrada fev–abr e alvo mai–jul/2026",
                  "Protocolo preexistente: ≥8 janelas completas de seis meses até abril e seis valores de teste completos.", classe,
                  f"{nj} janelas históricas; {int(serie[periodo26].notna().sum())}/6 valores de entrada+alvos.",
                  "Elegibilidade computacional retrospectiva, sem garantia de desempenho; janelas sobrepostas não são independentes.",
                  "Manter no teste principal documentado; comparar baselines sem novo treino." if classe == APTO else
                  "Somente avaliação complementar separada com modelos históricos, sem novo fit." if teste else "Não avaliar alvos/entradas ausentes; conferir competências.")
        regiao = regioes.loc[codigo]
        ncoorte = int((completo12 & regioes.eq(regiao)).sum())
        universo = int(catalogo.loc[regiao, "municipios_catalogo"])
        classe = (APTO if ncoorte == universo else CAUTELA) if completo12.loc[codigo] else NAO_CONCLUSIVO
        adicionar(codigo, REGIONAL, "fev–jul/2025 versus fev–jul/2026",
                  "Município deve ter 12 valores; extrapolação regional exige todos os municípios do catálogo.", classe,
                  f"Município: {n12}/12 valores; coorte regional: {ncoorte}/{universo} municípios do catálogo.",
                  "Coorte fixa não representa automaticamente a região inteira; mesorregião histórica não é região de saúde.",
                  "Exibir denominador regional e restringir conclusão à coorte." if completo12.loc[codigo] else "Conferir lacunas municipais antes de incluir na comparação regional.")
        adicionar(codigo, AUXILIARES, "35 meses; referências IBGE/CNES não harmonizadas",
                  "Requer valores e fonte documentada, unidade, ano/competência, correspondência territorial e denominador positivo.", NAO_CONCLUSIVO,
                  "CSV não contém população, idosos, vínculos SUS ou CNES; exportações cadastrais não certificam compatibilidade.",
                  "Ausência de componentes compatíveis impede taxas e interpretação de oferta efetiva.",
                  "Obter e harmonizar referências IBGE/CNES; suspender taxas e conclusão assistencial.")
    municipais = pd.DataFrame(linhas)
    regionais = []
    for regiao in catalogo.index:
        universo = int(catalogo.loc[regiao, "municipios_catalogo"])
        presentes = int(regioes.eq(regiao).sum())
        completos = int((completo12 & regioes.eq(regiao)).sum())
        for escopo in ["Coorte fixa comparável", "Total do universo regional"]:
            classe = (APTO if completos else NAO_CONCLUSIVO) if escopo.startswith("Coorte") else (APTO if completos == universo else NAO_CONCLUSIVO)
            regionais.append(dict(analise_avaliada=ANUAL, regiao=regiao, escopo=escopo,
                criterio_aplicado="Todos os 12 valores em cada integrante; total regional exige todo o catálogo.",
                classificacao=classe, municipios_na_fonte=presentes, municipios_comparaveis=completos,
                municipios_catalogo=universo, evidencia_objetiva=f"{completos} completos / {presentes} na fonte / {universo} no catálogo.",
                limitacao_identificada="Resultado da coorte não certifica o total regional ou situação assistencial.",
                encaminhamento_administrativo_recomendado="Publicar apenas coorte e denominador; conferir municípios e valores faltantes."))
    return municipais, pd.DataFrame(regionais)
