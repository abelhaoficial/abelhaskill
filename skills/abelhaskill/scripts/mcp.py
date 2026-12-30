#!/usr/bin/env python3
"""Servidor MCP da AbelhaSkill (stdio, sem dependencias), para programas que nao leem skills.
Registro no Claude Code:  claude mcp add abelhaskill -- python3 /caminho/abelhaskill/scripts/mcp.py
As ferramentas atuam na pasta em que o servidor foi aberto e so escrevem em .abelha/."""
import json
import subprocess
import sys
from pathlib import Path

ABELHA = Path(__file__).with_name("abelha.py")
TXT = {"type": "string"}


def f(desc, props, obrig, args, grava=False):
    return dict(desc=desc, esquema={"type": "object", "properties": props, "required": obrig, "additionalProperties": False},
                args=args, grava=grava)


FERRAMENTAS = {
    "ramo": f("O que um site ou sistema de um ramo precisa ter: acao principal, secoes, prova, funcoes e o que evitar.",
              {"texto": dict(TXT, description="Ex.: pizzaria, clinica, prefeitura")}, ["texto"], lambda a: ["ramo", "--", a["texto"]]),
    "direcao": f("Sorteia direcoes visuais (paleta, fontes, layout, movimento, arte) evitando as ja usadas.",
                 {"ramo": TXT, "tipo": {"type": "string", "enum": ["vender", "operar", "ler"]},
                  "quantidade": {"type": "integer", "minimum": 1, "maximum": 4}}, [],
                 lambda a: ["direcao"] + ["--ramo=" + a.get("ramo", "")] * ("ramo" in a) + ["--tipo=" + a.get("tipo", "vender")] * ("tipo" in a)
                 + ["--n=%d" % a.get("quantidade", 3)]),
    "mostrar": f("Gera .abelha/opcoes.html com a previa das direcoes lado a lado.",
                 {"codigos": {"type": "array", "items": TXT, "minItems": 1, "maxItems": 4}, "ramo": TXT}, ["codigos"],
                 lambda a: ["mostrar"] + ["--ramo=" + a.get("ramo", "")] * ("ramo" in a) + ["--"] + a["codigos"], True),
    "usar": f("Registra a direcao escolhida e cria .abelha/design.json e .abelha/tokens.css.", {"codigo": TXT}, ["codigo"],
              lambda a: ["usar", "--", a["codigo"]], True),
    "buscar": f("Busca regras de UX, graficos, icones, fontes, estilos, logo, slides ou guias de uma tecnologia. Aceita portugues.",
                {"texto": TXT, "area": TXT, "tecnologia": TXT}, ["texto"],
                lambda a: ["buscar"] + ["--em=" + a.get("area", "")] * ("area" in a) + ["--tech=" + a.get("tecnologia", "")] * ("tecnologia" in a) + ["--", a["texto"]]),
    "desvio": f("Mostra cores e fontes do codigo que fugiram do design escolhido.", {"pasta": TXT}, [],
                lambda a: ["desvio", "--", a.get("pasta", ".")]),
    "visual": f("Procura sinais de design generico de IA no codigo.", {"pasta": TXT}, [], lambda a: ["visual", "--", a.get("pasta", ".")]),
    "seguranca": f("Triagem de riscos: segredos no codigo, SQL montado, XSS, regras abertas.", {"pasta": TXT}, [],
                   lambda a: ["seguranca", "--", a.get("pasta", ".")]),
}


def valida(esq, a):
    if not isinstance(a, dict):
        return "argumentos invalidos"
    for k in esq["required"]:
        if k not in a:
            return "falta " + k
    for k, v in a.items():
        t = esq["properties"].get(k)
        if not t:
            return "argumento desconhecido: " + k
        ok = {"string": lambda: isinstance(v, str) and (v in t.get("enum", [v])),
              "integer": lambda: type(v) is int and t["minimum"] <= v <= t["maximum"],
              "array": lambda: isinstance(v, list) and t["minItems"] <= len(v) <= t["maxItems"] and all(isinstance(x, str) for x in v)}
        if not ok[t["type"]]():
            return "valor invalido em " + k
    return None


def atende(m):
    metodo, p = m.get("method"), m.get("params") or {}
    if metodo == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "abelhaskill", "version": "1.3.0"}}
    if metodo == "ping":
        return {}
    if metodo == "tools/list":
        return {"tools": [{"name": n, "description": x["desc"], "inputSchema": x["esquema"],
                           "annotations": {"readOnlyHint": not x["grava"], "destructiveHint": False}} for n, x in FERRAMENTAS.items()]}
    if metodo == "tools/call":
        x = FERRAMENTAS.get(p.get("name"))
        a = p.get("arguments") or {}
        erro = "ferramenta desconhecida" if not x else valida(x["esquema"], a)
        if erro:
            return {"content": [{"type": "text", "text": erro}], "isError": True}
        try:
            r = subprocess.run([sys.executable, str(ABELHA)] + x["args"](a), capture_output=True, text=True, encoding="utf-8",
                               timeout=60, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return {"content": [{"type": "text", "text": "passou de 60 segundos"}], "isError": True}
        falhou = r.returncode != 0 and not r.stdout.strip()  # codigo 1 com texto quer dizer "achou problemas"
        return {"content": [{"type": "text", "text": (r.stdout or r.stderr).strip()[:20000] or "sem resultado"}], "isError": falhou}
    raise LookupError(metodo)


def main():
    for s in (sys.stdin, sys.stdout):
        s.reconfigure(encoding="utf-8")
    for linha in sys.stdin:
        if not linha.strip():
            continue
        ident = None
        try:
            m = json.loads(linha)
            ident = m.get("id")
            if ident is None:  # notificacao nao tem resposta
                continue
            saida = {"result": atende(m)}
        except LookupError:
            saida = {"error": {"code": -32601, "message": "metodo desconhecido"}}
        except (ValueError, AttributeError):
            saida = {"error": {"code": -32700, "message": "mensagem invalida"}}
        except Exception as e:
            saida = {"error": {"code": -32603, "message": type(e).__name__}}
        print(json.dumps(dict(jsonrpc="2.0", id=ident, **saida), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
