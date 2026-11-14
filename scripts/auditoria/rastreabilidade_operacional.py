"""Valida declarações de um sidecar futuro, sem certificar execução/procedência.

Não acessa Oracle, modelos, arquivos ou API. Não fabrica rodadas para o legado.
IDs de modelos ajustados para avaliação e previsão devem ser distintos se houver
novo ajuste: cada ID corresponde a seus próprios parâmetros, pesos e scalers.
"""
from __future__ import annotations
from datetime import datetime
import math
import re


def validar_manifesto_rodada(manifesto: dict) -> dict:
    erros = []
    def obter(obj,chave,tipo,caminho):
        valor=obj.get(chave) if isinstance(obj,dict) else None
        if not isinstance(valor,tipo) or isinstance(valor,bool) or valor in ("",None):
            erros.append(caminho+" ausente/inválido"); return None
        return valor
    def hash_(obj,chave,caminho):
        valor=obter(obj,chave,str,caminho)
        if valor is not None and not re.fullmatch(r"[a-f0-9]{64}",valor):erros.append(caminho+" SHA-256 inválido")
        return valor
    def mes(obj,chave,caminho):
        valor=obter(obj,chave,str,caminho)
        if valor is not None and not re.fullmatch(r"[1-9][0-9]{3}-(0[1-9]|1[0-2])",valor):
            erros.append(caminho+" competência inválida");return None
        return valor
    def periodo(obj,caminho):
        inicio,fim=mes(obj,"inicio",caminho+".inicio"),mes(obj,"fim",caminho+".fim")
        if inicio and fim and inicio>fim:erros.append(caminho+" período invertido")
        return inicio,fim
    def positivo(obj,chave,caminho):
        n=obter(obj,chave,int,caminho)
        if n is not None and n<=0:erros.append(caminho+" deve ser positivo")
        return n

    if not isinstance(manifesto,dict):manifesto={}
    if manifesto.get("versao_contrato")!="fisiomapa-rodada-v1":erros.append("versao_contrato inválida")
    obter(manifesto,"rodada_id",str,"rodada_id")
    data=obter(manifesto,"gerado_em",str,"gerado_em")
    if data:
        try:
            instante=datetime.fromisoformat(data)
            if instante.tzinfo is None:erros.append("gerado_em exige fuso")
        except ValueError:erros.append("gerado_em inválido")
    fonte=obter(manifesto,"fonte",dict,"fonte") or {}
    for chave in ["origem","versao"]:obter(fonte,chave,str,"fonte."+chave)
    hash_(fonte,"painel_sha256","fonte.painel_sha256")
    hash_(fonte,"codigo_sha256","fonte.codigo_sha256")
    avaliacao=obter(manifesto,"avaliacao",dict,"avaliacao") or {}
    inicio_teste,fim_teste=periodo(avaliacao,"avaliacao")
    for chave in ["coorte_sha256","alvos_sha256"]:hash_(avaliacao,chave,"avaliacao."+chave)
    n_alvos=positivo(avaliacao,"n_alvos","avaliacao.n_alvos")
    obter(avaliacao,"unidade",str,"avaliacao.unidade")
    modelos=obter(manifesto,"modelos",dict,"modelos") or {}
    if not modelos:erros.append("modelos vazio")
    fins_treino={}
    for modelo_id,modelo in modelos.items():
        caminho="modelos."+str(modelo_id)
        if not isinstance(modelo,dict):erros.append(caminho+" inválido");continue
        for chave in ["familia","versao"]:obter(modelo,chave,str,caminho+"."+chave)
        for chave,tipo in [("parametros",dict),("transformacoes",list)]:obter(modelo,chave,tipo,caminho+"."+chave)
        _,fins_treino[modelo_id]=periodo(modelo,caminho)
        hash_(modelo,"coorte_treino_sha256",caminho+".coorte_treino_sha256")
        if modelo.get("familia")!="media_movel":
            hash_(modelo,"pesos_sha256",caminho+".pesos_sha256")
            scalers=obter(modelo,"scalers_sha256",list,caminho+".scalers_sha256")
            # Lista vazia exige declaração explícita de ausência de normalização.
            if scalers==[] and modelo.get("normalizacao")!="nenhuma":erros.append(caminho+" scalers não identificados")
            for i,h in enumerate(scalers or []):hash_({"h":h},"h",caminho+f".scalers_sha256[{i}]")
    metricas=obter(avaliacao,"metricas",list,"avaliacao.metricas") or []
    if not metricas:erros.append("avaliacao.metricas vazia")
    vistos=set()
    for metrica in metricas:
        mid=metrica.get("modelo_id") if isinstance(metrica,dict) else None
        if not isinstance(metrica,dict):erros.append("métrica inválida");continue
        if not isinstance(mid,str):erros.append("métrica sem modelo_id textual");continue
        if mid not in modelos or mid in vistos:erros.append("métrica com modelo ausente/repetido")
        vistos.add(mid)
        for chave in ["coorte_sha256","alvos_sha256","n_alvos","unidade"]:
            if metrica.get(chave)!=avaliacao.get(chave):erros.append("métrica diverge de avaliacao."+chave)
        if mid in fins_treino and inicio_teste and fins_treino[mid] and fins_treino[mid]>=inicio_teste:
            erros.append("modelo avaliado usa período de treino sobreposto aos alvos")
        for chave in ["mae","rmse","mape"]:
            if chave not in metrica and chave!="mae":continue
            valor=metrica.get(chave)
            if chave=="mape" and valor is None:continue
            if isinstance(valor,bool) or not isinstance(valor,(int,float)) or not math.isfinite(valor) or valor<0:
                erros.append("métrica "+chave+" inválida")
        if "mape" in metrica:
            n=metrica.get("n_alvos_mape")
            if isinstance(n,bool) or not isinstance(n,int) or n<0 or (n_alvos is not None and n>n_alvos):
                erros.append("n_alvos_mape inválido")
            elif (n==0)!=(metrica.get("mape") is None):erros.append("MAPE incompatível com exclusões")
    previsoes=obter(manifesto,"previsoes",dict,"previsoes") or {}
    primeiro,ultimo=periodo(previsoes,"previsoes")
    nm=positivo(previsoes,"n_municipios","previsoes.n_municipios")
    nl=positivo(previsoes,"n_linhas","previsoes.n_linhas")
    for chave in ["coorte_sha256","sha256"]:hash_(previsoes,chave,"previsoes."+chave)
    if primeiro and ultimo:
        meses=12*(int(ultimo[:4])-int(primeiro[:4]))+int(ultimo[5:])-int(primeiro[5:])+1
        if meses!=3 or (nm and nl and nl!=3*nm):erros.append("previsoes exige três competências e cardinalidade compatível")
        if fim_teste and fim_teste>=primeiro:erros.append("previsoes não são posteriores à avaliação")
    for campo in ["modelo_id","baseline_id"]:
        mid=previsoes.get(campo)
        if campo=="baseline_id" and mid is None:continue
        if not isinstance(mid,str) or mid not in modelos:erros.append("previsoes."+campo+" sem modelo identificado")
        elif primeiro and fins_treino.get(mid) and fins_treino[mid]>=primeiro:erros.append("treino posterior ao início da previsão")
    indice=obter(manifesto,"indice",dict,"indice") or {}
    for chave in ["sha256","previsoes_sha256","coorte_sha256"]:hash_(indice,chave,"indice."+chave)
    obter(indice,"formula_versao",str,"indice.formula_versao")
    if indice.get("previsoes_sha256")!=previsoes.get("sha256"):erros.append("indice não referencia as mesmas previsões")
    if indice.get("coorte_sha256")!=previsoes.get("coorte_sha256"):erros.append("indice diverge da coorte prevista")
    api=manifesto.get("api")
    if api is not None:
        if not isinstance(api,dict):erros.append("api inválida")
        else:
            if api.get("rodada_id")!=manifesto.get("rodada_id") or api.get("indice_sha256")!=indice.get("sha256"):
                erros.append("api não referencia a mesma rodada/índice")
            hash_(api,"resposta_sha256","api.resposta_sha256")
    return {"estrutura_e_declaracoes_validas":not erros,"erros":erros,
            "api_declarada":api is not None,"execucao_comprovada":False,
            "procedencia_oficial_certificada":False,
            "limite":"Somente consistência declarada: conferir bytes e observações da execução antes de promover qualquer rodada."}
