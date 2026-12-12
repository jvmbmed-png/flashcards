"""Ponte entre a skill /flashcards e o Anki (via AnkiConnect, porta 8765).

Uso:
  python anki.py config                 -> configuração de primeiro uso (JSON, sem precisar do Anki)
  python anki.py setup <pasta_csv> [pasta_livros]  -> grava config.json
  python anki.py status                 -> online?, baralhos, tipos de nota
  python anki.py enviar cards.json      -> cria o baralho e adiciona os cards
  python anki.py csv cards.json [pasta] -> salva .csv importável (fallback)
  python anki.py abrir                  -> abre o Anki e espera o AnkiConnect

Formato do cards.json:
{
  "deck": "LHM::Tema",
  "tags": ["tag_geral"],
  "cards": [
    {"tipo": "basico", "frente": "...", "verso": "...", "tags": ["x"]},
    {"tipo": "cloze",  "texto": "... {{c1::...}} ...", "extra": "..."}
  ]
}
Saída: JSON em stdout. Código 2 = Anki fechado/AnkiConnect inacessível.
"""
import csv
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

URL = "http://127.0.0.1:8765"
SKILL_DIR = Path(__file__).resolve().parent
CONFIG = SKILL_DIR / "config.json"
ANKI_CANDIDATOS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Anki" / "anki.exe",
    Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Anki" / "anki.exe",
    Path("/Applications/Anki.app"),
]
MODELOS = {  # tipo -> (nome do modelo, campo1, campo2); o 1º disponível vence
    "basico": [("Básico", "Frente", "Verso"), ("Basic", "Front", "Back")],
    "cloze": [("Omissão de Palavras", "Texto", "Verso Extra"), ("Cloze", "Text", "Back Extra")],
}

sys.stdout.reconfigure(encoding="utf-8")


def ler_config():
    if CONFIG.exists():
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    return {}


def achar_anki():
    for c in ANKI_CANDIDATOS:
        if c.exists():
            return c
    return None


def saida(obj, codigo=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(codigo)


def chamar(acao, **params):
    corpo = json.dumps({"action": acao, "version": 6, "params": params}).encode("utf-8")
    req = urllib.request.Request(URL, corpo, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        resp = json.loads(r.read().decode("utf-8"))
    if resp.get("error"):
        raise RuntimeError(f"{acao}: {resp['error']}")
    return resp["result"]


def online():
    try:
        chamar("version")
        return True
    except Exception:
        return False


CHAVES = {"basico": ("básico", "basic", "basique", "básica"), "cloze": ("cloze", "omissão", "omision", "lückentext")}


def resolver_modelos(nomes_disponiveis):
    escolhidos = {}
    for tipo, opcoes in MODELOS.items():
        for m in opcoes:
            if m[0] in nomes_disponiveis:
                escolhidos[tipo] = m
                break
        else:  # Anki em outro idioma: procura pelo nome e lê os campos
            for nome in sorted(nomes_disponiveis, key=len):
                n = nome.lower()
                if any(k in n for k in CHAVES[tipo]) and (tipo == "cloze" or "revers" not in n and "invers" not in n):
                    try:
                        campos = chamar("modelFieldNames", modelName=nome)
                    except Exception:
                        continue
                    if len(campos) >= 2:
                        escolhidos[tipo] = (nome, campos[0], campos[1])
                        break
    return escolhidos


def carregar(caminho):
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if not dados.get("deck") or not dados.get("cards"):
        saida({"erro": "cards.json precisa de 'deck' e 'cards'"}, 1)
    return dados


def montar(card, tags_gerais, modelos):
    tipo = card.get("tipo", "basico")
    nome, c1, c2 = modelos[tipo]
    if tipo == "cloze":
        campos = {c1: card["texto"], c2: card.get("extra", "")}
    else:
        campos = {c1: card["frente"], c2: card["verso"]}
    tags = sorted({t.replace(" ", "_") for t in tags_gerais + card.get("tags", [])})
    return nome, campos, tags


def cmd_status():
    if not online():
        saida({"online": False}, 2)
    modelos = chamar("modelNames")
    saida({
        "online": True,
        "baralhos": chamar("deckNames"),
        "modelos_usados": {k: v[0] for k, v in resolver_modelos(modelos).items()},
    })


def cmd_enviar(caminho):
    dados = carregar(caminho)
    if not online():
        saida({"online": False, "erro": "Anki fechado ou AnkiConnect inacessível"}, 2)
    modelos = resolver_modelos(chamar("modelNames"))
    faltam = {c.get("tipo", "basico") for c in dados["cards"]} - set(modelos)
    if faltam:
        saida({"erro": f"tipo de nota não encontrado no Anki: {sorted(faltam)}"}, 1)
    deck = dados["deck"]
    novo = deck not in chamar("deckNames")
    chamar("createDeck", deck=deck)
    notas = []
    for card in dados["cards"]:
        nome, campos, tags = montar(card, dados.get("tags", []), modelos)
        notas.append({"deckName": deck, "modelName": nome, "fields": campos, "tags": tags,
                      "options": {"allowDuplicate": False, "duplicateScope": "deck"}})
    checagem = chamar("canAddNotesWithErrorDetail", notes=notas)
    adicionados, recusados = 0, []
    for i, (nota, ok) in enumerate(zip(notas, checagem)):
        if not ok["canAdd"]:
            recusados.append({"card": i + 1, "motivo": ok.get("error")})
            continue
        try:
            chamar("addNote", note=nota)
            adicionados += 1
        except Exception as e:
            recusados.append({"card": i + 1, "motivo": str(e)})
    saida({"online": True, "baralho": deck, "baralho_novo": novo,
           "adicionados": adicionados, "recusados": recusados})


def cmd_csv(caminho, pasta=None):
    dados = carregar(caminho)
    modelos = {k: v[0] for k, v in MODELOS.items()}  # nomes padrão da sua coleção
    pasta = Path(pasta) if pasta else Path(ler_config().get("csv") or Path.home() / "Flashcards")
    pasta.mkdir(parents=True, exist_ok=True)
    base = dados["deck"].split("::")[-1].lower().replace(" ", "-")
    arq = pasta / f"{date.today().isoformat()}_{base}.csv"
    with arq.open("w", encoding="utf-8", newline="") as f:
        f.write("#separator:Comma\n#html:true\n#notetype column:1\n#deck column:2\n#tags column:5\n")
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        for card in dados["cards"]:
            nome, campos, tags = montar(card, dados.get("tags", []), modelos)
            w.writerow([nome, dados["deck"], *campos.values(), " ".join(tags)])
    saida({"csv": str(arq), "cards": len(dados["cards"])})


def cmd_config():
    c = ler_config()
    anki = achar_anki()
    saida({
        "configurado": bool(c.get("csv")),
        "config": c,
        "anki_instalado": str(anki) if anki else None,
        "ankiconnect_respondendo": online(),
    })


def cmd_setup(pasta_csv, pasta_livros=None):
    c = {"csv": str(Path(pasta_csv).expanduser().resolve())}
    if pasta_livros:
        c["livros"] = str(Path(pasta_livros).expanduser().resolve())
    Path(c["csv"]).mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    cmd_config()


def cmd_abrir():
    if online():
        saida({"online": True, "ja_estava_aberto": True})
    exe = achar_anki()
    if not exe:
        saida({"online": False, "erro": "Anki não encontrado no computador (instalar em apps.ankiweb.net)"}, 2)
    if exe.suffix == ".app":
        subprocess.Popen(["open", "-a", str(exe)])
    else:
        subprocess.Popen([str(exe)], close_fds=True)
    for _ in range(45):
        time.sleep(1)
        if online():
            saida({"online": True, "ja_estava_aberto": False})
    saida({"online": False, "erro": "Anki abriu mas não respondeu em 45 s: o complemento AnkiConnect (código 2055492159) está instalado? Há janela de perfil/sincronização aberta?"}, 2)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        saida({"erro": __doc__}, 1)
    cmd, resto = args[0], args[1:]
    {"config": cmd_config, "setup": cmd_setup, "status": cmd_status, "enviar": cmd_enviar, "csv": cmd_csv, "abrir": cmd_abrir}.get(
        cmd, lambda *a: saida({"erro": f"comando desconhecido: {cmd}"}, 1))(*resto)
